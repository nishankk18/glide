"""Instant commands: matched before any model call, run through the safety
gate and the session's mode. No TCP, no model, no key, no real input."""

import asyncio
import json
import socket
import statistics
import sys
import time
from contextlib import asynccontextmanager
from io import BytesIO

import pytest
from PIL import Image

from glide import instant
from glide.commands import Command, Rejected, parse_line
from glide.config import Config
from glide.safety.gate import SafetyGate
from glide.server import Hub
from glide.server.session import HEADER
from ws_test_server import socket_dir, ws_connection


# ------------------------------------------------------------------ grammar
@pytest.mark.parametrize(
    "text, kind, extra",
    [
        ("scroll down", "scroll", dict(dy=360)),
        ("Scroll up 5", "scroll", dict(dy=-600)),
        ("scroll down by 2 notches", "scroll", dict(dy=240)),
        ("scroll down a bit", "scroll", dict(dy=120)),
        ("scroll up a lot", "scroll", dict(dy=-960)),
        ("please scroll down.", "scroll", dict(dy=360)),
        ("Scroll down a full page", "scroll", dict(pages=1.0, dy=0)),
        ("scroll down a page", "scroll", dict(pages=1.0)),
        ("scroll up one whole screen", "scroll", dict(pages=-1.0)),
        ("scroll down 2 pages", "scroll", dict(pages=2.0)),
        ("scroll down three pages", "scroll", dict(pages=3.0)),
        ("scroll up half a page", "scroll", dict(pages=-0.5)),
        ("page down", "scroll", dict(pages=1.0)),
        ("Page up.", "scroll", dict(pages=-1.0)),
        ("Another page, please", "scroll", dict(pages=1.0)),
        ("one more page", "scroll", dict(pages=1.0)),
        ("next tab", "press", dict(keys=("control", "tab"))),
        ("go to the previous tab", "press", dict(keys=("control", "shift", "tab"))),
        ("zoom in", "press", dict(keys=("cmd", "="))),
        ("zoom out", "press", dict(keys=("cmd", "-"))),
        ("press cmd+t", "press", dict(keys=("cmd", "t"))),
        ("press command shift t", "press", dict(keys=("cmd", "shift", "t"))),
        ("press return", "press", dict(keys=("return",))),
        ("click", "click", dict(count=1, button="left")),
        ("double click", "click", dict(count=2)),
        ("right-click here", "click", dict(button="right")),
        ("type hello world", "type", dict(text="hello world")),
        ('type "see you at 5, ok"', "type", dict(text="see you at 5, ok")),
        ("open Safari", "open", dict(text="Safari")),
        ("open the Downloads folder", "open", dict(text="Downloads")),
        ("open System Settings", "open", dict(text="System Settings")),
        ("open ~/Projects", "open", dict(text="~/Projects")),
    ],
)
def test_grammar_matches(text, kind, extra):
    m = instant.match(text, platform="macos")  # cmd zoom; ctrl off macOS (test_platform.py)
    assert m is not None and m.kind == kind
    for k, v in extra.items():
        assert getattr(m, k) == v


@pytest.mark.parametrize(
    "text",
    [
        "find the cheapest flight to Lisbon",
        "open settings and turn on dark mode",
        "open the file in Preview",
        "open the page I had open yesterday",
        "delete that",
        "send it",
        "buy it now",
        "type a reply to Anna",
        "type thanks, see you then",
        "press the blue button",
        "scroll down and click buy",
        "scroll down 500",
        "click the Send button",
        "again",  # no scroll yet
        "a little more",
        "",
        "   ",
        "type",
        "open",
    ],
)
def test_everything_else_goes_to_the_model(text):
    assert instant.match(text) is None


def test_again_and_a_little_more_only_within_15_s_of_a_scroll():
    last = (100.0, 0, 360)
    again = instant.match("again", last_scroll=last, now=114.9)
    assert again.kind == "repeat" and again.scale == 1.0
    more = instant.match("a little more", last_scroll=last, now=101)
    assert more.kind == "repeat" and more.scale == 0.5
    assert instant.plan(more, 200, 100) == ["scroll 100 50 0 180"]
    assert instant.plan(again, 200, 100) == ["scroll 100 50 0 360"]
    assert instant.match("again", last_scroll=last, now=115.1) is None
    assert instant.match("keep going", last_scroll=(0, 0, -120), now=3).dy == -120
    # Half of a one-line scroll is still one line, same direction.
    assert instant.plan(instant.match("a bit more", last_scroll=(0, 0, -40), now=1), 10, 10) == ["scroll 5 5 0 -40"]


def test_a_page_is_most_of_the_frame_height_and_another_page_repeats_it():
    """Demo parity: "Scroll down a full page" then "Another page, please" run
    with no model call, so they fit a 3 to 4 second budget."""
    page = instant.match("Scroll down a full page")
    assert instant.plan(page, 1280, 800) == ["scroll 640 400 0 680"]  # 85% of 800
    assert instant.plan(instant.match("scroll up 2 pages"), 1280, 800) == ["scroll 640 400 0 -1360"]
    assert instant.plan(instant.match("scroll down half a page"), 1280, 800, (10, 20)) == ["scroll 10 20 0 340"]
    # Within 15 s of a scroll, "another page" repeats that scroll, direction included.
    up = instant.match("Another page, please", last_scroll=(100.0, 0, -680), now=105.0)
    assert up.kind == "repeat" and instant.plan(up, 1280, 800) == ["scroll 640 400 0 -680"]
    # Later than that, or with no scroll before, it is one page down.
    late = instant.match("another page", last_scroll=(100.0, 0, -680), now=130.0)
    assert late.kind == "scroll" and late.pages == 1.0
    assert instant.match("another one", last_scroll=(100.0, 0, 680), now=101.0).kind == "repeat"
    # Not page scrolls: these still go to the model.
    for text in (
        "another",
        "another one",
        "scroll down 40 pages",
        "scroll down a page and click the link",
        "go to the next page of results",
        "another tab",
    ):
        assert instant.match(text) is None, text


def test_plan_lines_parse_and_pass_through_the_gate():
    lines = []
    for text in ["scroll down", "next tab", "zoom in", "press cmd+t", "type hi", "open Safari"]:
        lines += instant.plan(instant.match(text, platform="macos"), 640, 400)
    assert lines == [
        "scroll 320 200 0 360",
        "press control+tab",
        "press cmd+=",
        "press cmd+t",
        'type "hi"',
        'open "Safari"',
    ]
    for line in lines:
        assert isinstance(parse_line(line, width=640, height=400), Command)
    # The click needs the pointer; outside the frame it is refused.
    click = instant.match("click")
    assert instant.plan(click, 640, 400, (10, 20)) == ["click 10 20"]
    assert instant.plan(instant.match("right click"), 640, 400, (10, 20)) == ["click 10 20 right"]
    assert instant.plan(instant.match("double click"), 640, 400, (10, 20)) == ["double 10 20"]
    with pytest.raises(instant.InstantError):
        instant.plan(click, 640, 400, None)
    with pytest.raises(instant.InstantError):
        instant.plan(click, 640, 400, (700, 20))
    # Scrolls land at the pointer when it is over the frame.
    assert instant.plan(instant.match("scroll up"), 640, 400, (5, 6)) == ["scroll 5 6 0 -360"]


def test_open_is_a_gated_command():
    cmd = parse_line('open "Safari"')
    assert isinstance(cmd, Command) and cmd.verb == "open" and cmd.args["text"] == "Safari"
    assert isinstance(parse_line('open ""'), Rejected)
    assert SafetyGate().needs_risk_check(cmd)
    # Scrolls and the tab and zoom combos are navigation: no risk call.
    for text in ["scroll down", "next tab", "previous tab", "zoom in", "zoom out"]:
        line = instant.plan(instant.match(text), 640, 400)[0]
        assert not SafetyGate().needs_risk_check(parse_line(line, width=640, height=400)), line
    # Dangerous text typed instantly is still denied by the gate's rules.
    deny = asyncio.run(SafetyGate().check(parse_line(instant.plan(instant.match('type "sudo rm -rf /"'), 10, 10)[0])))
    assert deny.action == "deny"


def test_pointer_maps_through_region_or_display():
    class F:
        width, height = 128, 96
        meta = {"display": 7}

    displays = {7: {"id": 7, "width_pt": 64, "height_pt": 48, "scale": 2, "origin": [100, 50]}}
    assert instant.pointer_in_frame(110, 60, F, displays) == (20, 20)
    assert instant.pointer_in_frame(99, 60, F, displays) is None
    assert instant.pointer_in_frame(110, 60, F, {}) is None
    F.meta = {"display": 7, "region": [0, 0, 256, 192]}
    assert instant.pointer_in_frame(128, 96, F, displays) == (64, 48)
    assert instant.pointer_in_frame(float("nan"), 1, F, displays) is None


# ------------------------------------------------------------- session wire
def frame(seq=17):
    buf = BytesIO()
    Image.new("RGB", (128, 96), "white").save(buf, "JPEG")
    return HEADER.pack(1, 0.5, seq) + buf.getvalue()


async def send(ws, kind, **data):
    await ws.send(json.dumps(dict(type=kind, data=data)))


async def until(ws, kind, **fields):
    async with asyncio.timeout(3):
        while True:
            event = json.loads(await ws.recv())
            data = event["data"]
            if event["type"] == kind and fields.items() <= data.items():
                return data


class NoNetwork:
    """Fails and counts any attempt to reach the network (unix sockets pass).

    On Windows only, a connection to a socket this process listens on passes
    too: it never leaves the process, asyncio builds its self-pipe that way
    there, and the test server listens on loopback TCP (ws_test_server).
    The Windows proactor connects with ConnectEx, not socket.connect, so there
    an asyncio connection to an IP literal is not seen by this guard."""

    def __init__(self, monkeypatch):
        self.calls = []
        real_connect = socket.socket.connect
        real_connect_ex = socket.socket.connect_ex
        real_listen = socket.socket.listen
        listening = set()
        me = self

        def listen(sock, *args):
            result = real_listen(sock, *args)
            if sock.family in (socket.AF_INET, socket.AF_INET6):
                listening.add(sock.getsockname()[:2])
            return result

        def leaves_process(sock, address):
            return sock.family in (socket.AF_INET, socket.AF_INET6) and tuple(address[:2]) not in listening

        def connect(sock, address):
            if leaves_process(sock, address):
                me.calls.append(("connect", address))
                raise AssertionError(f"network call to {address}")
            return real_connect(sock, address)

        def connect_ex(sock, address):
            if leaves_process(sock, address):
                me.calls.append(("connect_ex", address))
                raise AssertionError(f"network call to {address}")
            return real_connect_ex(sock, address)

        def getaddrinfo(*args, **kwargs):
            me.calls.append(("getaddrinfo", args[:2]))
            raise AssertionError("DNS lookup")

        def no_model(*args, **kwargs):
            me.calls.append(("model", args[:1]))
            raise AssertionError("a model was built")

        if sys.platform == "win32":
            monkeypatch.setattr(socket.socket, "listen", listen)
        monkeypatch.setattr(socket.socket, "connect", connect)
        monkeypatch.setattr(socket.socket, "connect_ex", connect_ex)
        monkeypatch.setattr(socket, "getaddrinfo", getaddrinfo)
        monkeypatch.setattr("glide.server.session.get_provider", no_model)


@asynccontextmanager
async def client(mode="dry-run", **cfg):
    # A real provider and decider spec with no key set: instant commands must
    # not need either.
    config = Config(**{"provider": "openai:gpt-6-luna", "decider": "openai:gpt-6-luna", "stt": "fake:search", **cfg})
    hub = Hub(config)
    with socket_dir() as tmp:
        async with ws_connection(hub.websocket, tmp + "/ws") as ws:
            await send(
                ws,
                "session.create",
                mode=mode,
                modes=["dry-run", "background", "drive"],
                drive_consent=True,
                displays=[dict(id=7, width_pt=64, height_pt=48, scale=2, origin=[100, 50])],
            )
            await until(ws, "computer.label.updated", label="Listening")
            await ws.send(frame())
            await send(ws, "media.frame.meta", seq=17, display=7)
            s = next(iter(hub.sessions))
            await s.ring.wait_first()
            yield ws, s


async def ack(ws, c, ok=True, error=None):
    r = dict(cmd_id=c["cmd_id"], at=1, ok=ok)
    if error:
        r["error"] = error
    await send(ws, "computer.command.results", results=[r])


@pytest.mark.parametrize("platform", ["win32", "darwin"])
def test_no_network_passes_only_this_process_listeners_and_only_on_windows(monkeypatch, platform):
    monkeypatch.setattr(sys, "platform", platform)
    net = NoNetwork(monkeypatch)
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        server.listen()
        own = server.getsockname()
        blocked = [("127.0.0.1", 9), ("127.0.0.2", own[1])]  # a local model server; same port, other host
        if platform == "win32":
            with socket.socket() as inside:
                inside.connect(own)
        else:
            blocked.insert(0, own)  # macOS and Linux stay as strict as before
        for address in blocked:
            with socket.socket() as outside, pytest.raises(AssertionError, match="network call"):
                outside.connect(address)
    assert net.calls == [("connect", a) for a in blocked]


def test_done_check_scroll_down_text_to_posted_event_under_50_ms_no_network(monkeypatch):
    """Done check: typed "scroll down" -> `computer.commands` posted to the
    client and acknowledged, under 50 ms, with zero network calls."""
    for name in ("OPENAI_API_KEY", "OPENROUTER_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    net = NoNetwork(monkeypatch)
    to_command, to_ack = [], []

    async def run():
        async with client("dry-run") as (ws, s):
            for _ in range(7):
                t0 = time.perf_counter()
                await send(ws, "input.text.append", text="scroll down")
                c = (await until(ws, "computer.commands"))["cmds"][0]
                to_command.append((time.perf_counter() - t0) * 1000)
                assert c["line"] == "scroll 64 48 0 360" and c["mode"] == "dry-run"
                await ack(ws, c)
                report = await until(ws, "clock.report", cmd_id=c["cmd_id"])
                to_ack.append((time.perf_counter() - t0) * 1000)
                assert report["inf"] is not None
                await until(ws, "computer.label.updated", label="Listening")
                await asyncio.wait_for(s.job, 1)

    asyncio.run(run())
    print(
        f"\ninstant scroll: text->posted median {statistics.median(to_command):.1f} ms "
        f"(max {max(to_command):.1f}), text->acknowledged median {statistics.median(to_ack):.1f} ms "
        f"(max {max(to_ack):.1f}), network calls {len(net.calls)}"
    )
    assert net.calls == []
    assert statistics.median(to_command) < 50
    assert statistics.median(to_ack) < 50


def test_instant_runs_through_gate_and_mode(monkeypatch):
    NoNetwork(monkeypatch)

    async def run():
        async with client("background") as (ws, s):
            await send(ws, "input.text.append", text="next tab")
            safety = await until(ws, "computer.safety.finished")
            assert safety["outcome"] == "allow"  # control+tab is a safe navigation combo
            c = (await until(ws, "computer.commands"))["cmds"][0]
            assert c["line"] == "press control+tab" and c["mode"] == "background"
            await ack(ws, c)
            done = await until(ws, "task.updated", state="done")
            assert done["title"] == "next tab"
            await asyncio.wait_for(s.job, 1)

            # The gate's rules apply: dangerous text is denied, nothing is sent.
            await send(ws, "input.text.append", text='type "sudo rm -rf ~"')
            assert (await until(ws, "computer.safety.finished"))["outcome"] == "block"
            err = await until(ws, "error", code="instant")
            assert "did not run" in err["message"]
            await asyncio.wait_for(s.job, 1)
            assert not any(v == "type" for _, v, _ in s.acted)

    asyncio.run(run())


def test_again_repeats_the_last_scroll_and_click_uses_the_pointer(monkeypatch):
    NoNetwork(monkeypatch)

    async def run():
        async with client("drive") as (ws, s):
            await send(ws, "input.text.append", text="scroll down 2", pointer=dict(x=110, y=60))
            c = (await until(ws, "computer.commands"))["cmds"][0]
            assert c["line"] == "scroll 20 20 0 240" and c["mode"] == "drive"
            await ack(ws, c)
            await asyncio.wait_for(s.job, 1)
            # No pointer with this request (typed): the frame centre.
            await send(ws, "input.text.append", text="a little more")
            c = (await until(ws, "computer.commands"))["cmds"][0]
            assert c["line"] == "scroll 64 48 0 120"
            await ack(ws, c)
            await asyncio.wait_for(s.job, 1)
            # A typed "click" has no pointer: nothing is clicked.
            await send(ws, "input.text.append", text="click")
            assert "pointer" in (await until(ws, "error", code="instant"))["message"]
            await asyncio.wait_for(s.job, 1)
            await send(ws, "input.text.append", text="click", pointer=dict(x=110, y=60))
            c = (await until(ws, "computer.commands"))["cmds"][0]
            assert c["line"] == "click 20 20" and c["target"] == dict(x=20, y=20, display=7)
            await ack(ws, c)
            await asyncio.wait_for(s.job, 1)
            # Outside the frame: no click, a plain-words error.
            await send(ws, "input.text.append", text="click", pointer=dict(x=10, y=10))
            assert "pointer" in (await until(ws, "error", code="instant"))["message"]
            await asyncio.wait_for(s.job, 1)
            # A client refusal ends the instant task with its reason.
            await send(ws, "input.text.append", text="open Nonexistent App")
            c = (await until(ws, "computer.commands"))["cmds"][0]
            assert c["line"] == 'open "Nonexistent"'
            await ack(ws, c, ok=False, error="open_not_found")
            assert "no app or folder" in (await until(ws, "error", code="instant"))["message"]

    asyncio.run(run())


def test_spoken_click_lands_at_the_pointer_from_push_to_talk(monkeypatch):
    """Voice: synthesized PCM and a fake recognizer, never the microphone."""
    NoNetwork(monkeypatch)

    async def run():
        async with client("dry-run", stt="fake:click") as (ws, s):
            await ws.send(HEADER.pack(2, 0, 1) + b"\x00\x10\x00\xf0" * 1200)  # a square wave, not silence
            await send(ws, "input.audio.end", pointer=dict(x=132, y=74))
            c = (await until(ws, "computer.commands"))["cmds"][0]
            assert c["line"] == "click 64 48" and c["mode"] == "dry-run"
            await ack(ws, c)
            await until(ws, "task.updated", title="click", state="done")

    asyncio.run(run())


def test_unmatched_text_still_goes_to_the_model(monkeypatch):
    built = []

    class Planner:
        name = "fake:test"
        timing = None

        async def stream(self, *a, **kw):
            yield 'done "ok"\n'

    def provider(*args, **kwargs):
        built.append(args[0])
        return Planner()

    monkeypatch.setattr("glide.server.session.get_provider", provider)

    async def run():
        async with client("dry-run", decider="fake") as (ws, s):
            await send(ws, "input.text.append", text="find the cheapest flight")
            await until(ws, "computer.label.updated", label="Thinking")
            await ack(ws, (await until(ws, "computer.commands"))["cmds"][0])  # the model's done line
            await asyncio.wait_for(s.job, 3)
            # "again" with no scroll in the last 15 s is not instant either.
            await send(ws, "input.text.append", text="again")
            await until(ws, "computer.label.updated", label="Thinking")
            await ack(ws, (await until(ws, "computer.commands"))["cmds"][0])
            await asyncio.wait_for(s.job, 3)

    asyncio.run(run())
    assert built == ["openai:gpt-6-luna", "openai:gpt-6-luna"]


def test_click_kind_survives_tab_and_nbsp():
    from glide.instant import match, plan

    for sep in (" ", "\t", " ", "-"):
        assert plan(match(f"right{sep}click"), 100, 100, (50, 50)) == ["click 50 50 right"]
        assert plan(match(f"double{sep}click"), 100, 100, (50, 50)) == ["double 50 50"]


def test_a_question_mark_from_speech_to_text_does_not_hide_an_instant_command():
    from glide.instant import match

    assert match("Zoom in?", platform="macos").keys == ("cmd", "=")
    assert match("Scroll down?").kind == "scroll"
    assert match("Can you make this bigger?") is None  # a real question still goes to the model


def _table(*els):
    from glide.elements import parse_table

    return parse_table(dict(table="t", frame_seq=1, frame=[1280, 800], elements=list(els)))


NAME = dict(n=1, role="AXTextField", title="Name", x=10, y=10, w=80, h=20)
CITY = dict(n=2, role="AXTextField", title="City", x=10, y=40, w=80, h=20)
SAVE = dict(n=3, role="AXButton", title="Save", x=10, y=80, w=40, h=20)
SAVE_AS = dict(n=4, role="AXButton", title="Save as", x=60, y=80, w=40, h=20)
MORE = dict(n=5, role="AXLink", title="Learn more", x=10, y=120, w=60, h=14)
SUB = dict(n=6, role="AXCheckBox", title="Subscribe to updates", x=10, y=150, w=14, h=14)
LABEL = dict(n=7, role="AXStaticText", value="Save", x=200, y=80, w=40, h=14)


def test_named_presses_and_typing_need_no_model():
    from glide.instant import match_elements

    t = _table(NAME, CITY, SAVE, SAVE_AS, MORE, SUB, LABEL)
    assert match_elements("click the Learn more link", t) == ["press #5"]
    assert match_elements("Press Save", t) == ["press #3"]  # the exact name wins over "Save as"; text is not a button
    assert match_elements("tick the Subscribe to updates checkbox, then press Save", t) == ["press #6", "press #3"]
    assert match_elements("type Alex in the Name field and Pune in the City field, then press Save", t) == [
        'type #1 "Alex"',
        'type #2 "Pune"',
        "press #3",
    ]
    assert match_elements("On the test form page in Chrome, click the Learn more link", t) == ["press #5"]


def test_anything_unclear_is_left_to_the_model():
    from glide.instant import match_elements

    t = _table(NAME, CITY, SAVE, SAVE_AS, MORE, SUB)
    twins = _table(SAVE, dict(SAVE, n=8, x=300))
    for text in (
        "click the Delete button",  # no such element
        "press Save and email it to Sam",  # one part is not a named press
        "type Alex in the Phone field",  # no such field
        "type Alex in the Save field",  # a button is not a text field
        "summarise this page",
    ):
        assert match_elements(text, t) is None, text
    assert match_elements("click Subscribe", t) == ["press #6"]  # the only element whose name starts with it
    assert match_elements("press Save", twins) is None  # two elements with that name
    assert match_elements("press Save", None) is None


def test_minimize_is_an_instant_command_on_macos_only():
    from glide.instant import match

    assert match("Minimize.", platform="macos").keys == ("cmd", "m")
    assert match("minimise this window", platform="macos").keys == ("cmd", "m")
    assert match("minimize", platform="windows") is None
    assert match("minimize my costs", platform="macos") is None


def test_instant_commands_said_in_one_breath_run_in_order():
    from glide.instant import match_sequence, plan

    seq = match_sequence("Minimize Claude. Scroll down.", front="Claude", platform="macos")
    lines = plan(seq, 1000, 800, (500, 400))
    assert lines[0] == "press cmd+m" and lines[1].startswith("scroll 500 400") and len(lines) == 2
    assert plan(match_sequence("next tab, then zoom in", platform="macos"), 1000, 800) == [
        "press control+tab",
        "press cmd+=",
    ]
    assert match_sequence("minimize Claude", front="Claude", platform="macos").keys == ("cmd", "m")
    # Not the app in front, or a part the model must plan: nothing instant.
    assert match_sequence("minimize Safari", front="Claude", platform="macos") is None
    assert match_sequence("Scroll down. Email this page to Sam.", platform="macos") is None
    assert match_sequence("minimize Claude", front="Claude", platform="windows") is None


def _lines(text, front=None, platform="macos"):
    i = instant.match(text, platform=platform, front=front) or instant.match_sequence(
        text, platform=platform, front=front
    )
    return instant.plan(i, 1000, 800, (500, 400)) if i else None


@pytest.mark.parametrize(
    "text,front,lines",
    [
        ("okay, go back for me", None, ["press cmd+["]),
        ("Could you close this tab, please?", None, ["press cmd+w"]),
        ("reopen the closed tab", None, ["press cmd+shift+t"]),
        ("copy everything", None, ["press cmd+a", "press cmd+c"]),
        ("go to the third tab", "Google Chrome", ["press cmd+3"]),
        ("go to the third tab", "Notes", None),  # not a browser: the model looks
        ("close the window", "Preview", ["press cmd+w"]),
        ("close the window", "Safari", None),  # cmd+w there closes one tab only
        ("hide Notes", "Notes", ["press cmd+h"]),
        ("make it bigger", "Safari", ["press cmd+="]),
        ("make it bigger", "Keynote", None),  # "it" may be a picture
        ("switch to the next tab", None, ["press control+tab"]),
        ("scroll to the bottom", None, ["scroll 500 400 0 40800"]),
        ("find pricing on this page", None, ["press cmd+f", 'type "pricing"']),
        ("type hello and press enter", None, ['type "hello"', "press return"]),
        ("launch Calculator", None, ['open "Calculator"']),
        ("open up Finder", None, ['open "Finder"']),
        ("reload and scroll down", None, ["press cmd+r", "scroll 500 400 0 360"]),
        ("open Safari and scroll down", None, None),  # Safari is not up yet when the scroll would land
        ("type see you now", None, ['type "see you now"']),  # "now" is text here, not filler
        ("type ok google", None, ['type "ok google"']),
    ],
)
def test_everyday_requests_on_a_mac(text, front, lines):
    assert _lines(text, front) == lines


@pytest.mark.parametrize(
    "text,url",
    [
        ("go to github.com", "https://github.com"),
        ("open GitHub dot com", "https://github.com"),
        ("open github.com/nishankk18/glide", "https://github.com/nishankk18/glide"),
        ("google how tall is Mount Everest", "https://www.google.com/search?q=how+tall+is+Mount+Everest"),
        ("search youtube for a & b", "https://www.youtube.com/results?search_query=a+%26+b"),
        ("look up gliders on wikipedia", "https://en.wikipedia.org/w/index.php?search=gliders"),
        ("open report.pdf", None),
        ("open notes.app", None),
        ("open me@github", None),
        ("go to github.com:8080", None),
        ("google " + "x" * 300, None),
    ],
)
def test_web_addresses_come_only_from_the_users_words(text, url):
    assert instant.web_url(text) == url


def test_gate_asked_lines():
    from glide.commands import parse_line
    from glide.safety.gate import SafetyGate

    def verdict(line, asked, held=()):
        g = SafetyGate(None, platform="macos")
        g.asked = frozenset(asked)
        return asyncio.run(g.assess(parse_line(line, width=1000, height=800), held=held))

    v = verdict("press cmd+w", ["press cmd+w"])
    assert v.action == "allow" and v.backend == "asked"
    assert verdict("press cmd+w", []).backend != "asked"  # a model's line is judged as before
    assert verdict("press cmd+q", ["press cmd+q"]).backend != "asked"
    # Deletes, sends and Return ask even when the words were the user's own.
    assert verdict("press cmd+delete", ["press cmd+delete"]).action == "confirm"
    assert verdict("press cmd+return", ["press cmd+return"]).action == "confirm"
    assert verdict("press return", ["press return"]).action == "confirm"
    # A held key would turn it into another shortcut.
    assert verdict("press cmd+w", ["press cmd+w"], held={"shift"}).backend != "asked"


def test_asked_open_is_marked_and_a_name_that_is_no_app_goes_to_the_model(monkeypatch):
    async def run():
        async with client(mode="background") as (ws, s):
            s.platform = "macos"  # web addresses and spoken app names are for the Mac app
            await send(ws, "input.text.append", text="go to github.com")
            c = (await until(ws, "computer.commands"))["cmds"][0]
            assert c["line"] == 'open "https://github.com"' and c["asked"] is True
            await ack(ws, c)
            await asyncio.wait_for(s.job, 1)
            # The same request from an MCP client is not the user's own words.
            await s.call("run_task", text="go to github.com")
            c = (await until(ws, "computer.commands"))["cmds"][0]
            assert "asked" not in c
            await ack(ws, c, ok=False, error="open_not_found")
            await asyncio.wait_for(s.job, 1)
            planned = []

            async def plan(b, t):
                planned.append(t.title)
                s.tasks.done(t.id)

            monkeypatch.setattr(s, "plan", plan)
            monkeypatch.setattr(s, "brain", _keep_instant_brain(s.brain))
            monkeypatch.setattr("glide.server.session.scripted", lambda spec: False)
            await send(ws, "input.text.append", text="show me my inbox")
            c = (await until(ws, "computer.commands"))["cmds"][0]
            assert c["line"] == 'open "inbox"'
            await ack(ws, c, ok=False, error="open_not_found")
            await asyncio.wait_for(s.job, 2)
            assert planned == ["show me my inbox"]

    asyncio.run(run())


def _keep_instant_brain(real):
    return lambda *a, planning=False, **k: object() if planning else real(*a, **k)


def test_what_to_type_is_told_from_how_it_was_said():
    from glide.instant import match_elements

    terms = dict(n=8, role="AXLink", title="Terms and Conditions", x=10, y=200, w=60, h=14)
    signin = dict(n=9, role="AXButton", title="Continue to sign in", x=10, y=230, w=60, h=14)
    search = dict(n=10, role="AXTextField", title="Search", x=10, y=250, w=60, h=14)
    go = dict(n=11, role="AXButton", title="Search", x=80, y=250, w=60, h=14)
    t = _table(NAME, CITY, terms, signin, search, go)
    assert match_elements("put the word warmup in the search box", t) == ['type #10 "warmup"']
    assert match_elements('type "the end" in the Name field', t) == ['type #1 "the end"']
    assert match_elements("type a reply to Anna in the Name field", t) is None
    assert match_elements("put my address in the City field", t) is None
    assert match_elements("press Terms and Conditions", t) == ["press #8"]
    assert match_elements("click sign in", t) == ["press #9"]
    assert match_elements("search for gliders", t) == ['type #10 "gliders"', "press #11"]
    assert match_elements("search for gliders and open the first one", t) is None
    assert match_elements("search for gliders", _table(NAME)) is None


@pytest.mark.parametrize(
    "text,name",
    [
        ("Search for invoice in FixtureApp and open the second result", "FixtureApp"),
        ("In Calculator, work out 12 times 8", "Calculator"),
        ("find my packing list in the notes app", "notes"),
        ("write a tweet using Google Chrome", "Google Chrome"),
        ("find hotels in Paris", "Paris"),  # a candidate; the client knows no such app
        ("sign in to my account", None),
        ("put it in the search box", None),
    ],
)
def test_the_app_a_request_names(text, name):
    assert instant.named_app(text) == name


def test_return_in_a_message_box_asks_first():
    """A test run typed into a chat and pressed Return: the message was sent."""
    from glide.commands import parse_line
    from glide.safety.gate import SafetyGate

    def verdict(line, role, title):
        g = SafetyGate(None, platform="macos")
        el = dict(n=1, role=role, title=title)
        return asyncio.run(g.assess(parse_line(line, width=1000, height=800), targets=[el])).action

    assert verdict("press return", "AXTextArea", "Prompt") == "confirm"
    assert verdict("press return", "AXTextArea", "Search") == "allow"
    assert verdict("press return", "AXTextField", "City") == "allow"
    assert verdict("press space", "AXTextArea", "Prompt") == "allow"
