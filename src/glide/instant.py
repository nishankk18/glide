"""Instant commands: a small English grammar matched before any model call.

    open <app or folder>       -> open "<name>"
    scroll up|down [N]         -> scroll X Y 0 DY   (N notches of 3 lines, default 3)
    scroll down a [full] page | page down | scroll up 2 pages | half a page
                               -> scroll X Y 0 DY   (a page is 85% of the frame height)
    next tab | previous tab    -> press control+tab | press control+shift+tab
    zoom in | zoom out         -> press cmd+= | press cmd+-   (ctrl on Windows and Linux)
    go back, reload, new tab, close this tab, undo, copy, save, hide, full screen ...
                               -> the app shortcut            (macOS, _SHORTCUTS)
    go to github.com           -> open "https://github.com"   (the user's own words only)
    google X | search youtube for X -> open "https://...?q=X"
    press <key chord>          -> press <chord>
    click | double click | right click   -> at the pointer
    type <text>                -> type "<text>"
    again | a little more      -> within 15 s of a scroll: the same scroll
                                  (a little more: half of it)
    another page | one more page -> the same scroll again within 15 s, else one page down

A match becomes ordinary command lines. The session runs them through the
safety gate and its mode (dry-run, background, drive) exactly like lines a
model wrote. Anything else, including a phrase that only looks like one of
these ("open the settings and turn on dark mode", "type a reply to Anna"),
returns None and goes to the model as before. No model, network or key is
needed for a match.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

from .act.keys import parse_combo
from .platforms import resolve_platform
from .commands import MAX_TYPE_CHARS, quote

REPEAT_WINDOW_S = 15.0
NOTCH_PX = 120  # one scroll notch: 3 lines of 40 px in screenshot space
DEFAULT_NOTCHES = 3
MAX_NOTCHES = 30
MAX_OPEN_CHARS = 60
MAX_URL_CHARS = 200  # commands.MAX_OPEN_CHARS
PAGE_FRACTION = 0.85  # a page: this much of the frame height, so a little context stays
MAX_PAGES = 10

# Words that make a phrase a task for the model rather than an instant command.
_TASKY = re.compile(
    r"\b(and|then|in|into|on|onto|to|with|for|from|at|about|after|before|until|so|that|which|if)\b|[,;:!?]", re.I
)
_ARTICLE = re.compile(r"^(a|an|the|my|some|this|that|new)\b", re.I)
_OPEN_NAME = re.compile(r"^[\w .'&+~/-]+$")
_POLITE = re.compile(
    r"^(?:please\s+|(?:hey\s+|ok(?:ay)?\s+)?glide[,\s]+|(?:can|could|would|will)\s+you\s+|(?:ok(?:ay)?|now|um+|uh+|so|well|just)[,\s]+"
    r"|go\s+ahead\s+and\s+|i\s+(?:want|need)\s+you\s+to\s+|let'?s\s+)+",
    re.I,
)
# Said after a command, never part of it. Not cut from text to type ("type see you now").
_TRAILING = re.compile(r"(?:,?\s+(?:please|for me|now|right now|thanks|thank you|real quick))+[.!?]*$", re.I)
_TYPING = re.compile(r"^(?:type|write|enter|put)\s", re.I)
_SCROLL = re.compile(
    r"^scroll\s+(up|down)(?:\s+(?:by\s+)?(\d{1,3})(?:\s+(?:times|notches|steps|lines))?|\s+(a\s+(?:little\s+)?bit|a\s+little|a\s+lot|more))?$",
    re.I,
)
_NUM = {"a": 1, "one": 1, "1": 1, "two": 2, "three": 3, "four": 4, "five": 5}
_PAGE_SCROLL = re.compile(
    r"^(?:scroll|go|move)\s+(up|down)\s+(?:by\s+)?"
    r"(?:(half)\s+(?:a\s+|of\s+a\s+)?|(a|one|two|three|four|five|\d{1,2})\s+(?:full\s+|whole\s+|entire\s+)?)"
    r"(?:page|screen)s?$",
    re.I,
)
_PAGE_KEY = re.compile(r"^page\s+(up|down)$", re.I)
_ANOTHER_PAGE = re.compile(r"^(?:another|one\s+more|next)\s+(?:full\s+)?(?:page|screen)$|^another(?:\s+one)?$", re.I)
_TAB = re.compile(r"^(?:(?:go|switch)\s+to\s+)?(?:the\s+)?(next|previous|prev)\s+tab$", re.I)
_ZOOM = re.compile(r"^zoom\s+(in|out)$", re.I)
_CLICK = re.compile(r"^(double[\s-]?click|right[\s-]?click|click)(?:\s+(?:here|there|it|that))?$", re.I)
_REPEAT = re.compile(
    r"^(?:(again|once\s+more|one\s+more\s+time|keep\s+going|keep\s+scrolling|scroll\s+more|more)"
    r"|((?:a\s+)?(?:little|tiny|bit|wee)(?:\s+bit)?\s+more))$",
    re.I,
)


class InstantError(ValueError):
    """A matched command that cannot run here; the message is for the user."""


@dataclass(frozen=True)
class Intent:
    kind: str  # open | scroll | press | click | type | repeat
    text: str = ""  # open: the name; type: the text
    keys: tuple[str, ...] = ()
    dx: int = 0
    dy: int = 0
    button: str = "left"
    count: int = 1
    scale: float = 1.0  # repeat: 1 = again, 0.5 = a little more
    pages: float = 0.0  # scroll: signed pages (down > 0); plan() turns it into pixels of the frame
    parts: tuple = ()  # seq: the intents of a request said in one breath, in order


def _clean(text: str) -> str:
    s = text.strip().replace("’", "'")
    s = _POLITE.sub("", s)
    if _TYPING.match(s):
        s = re.sub(r",?\s+please[.!]*$", "", s, flags=re.I)
    else:
        s = _TRAILING.sub("", s.rstrip(" .!?"))
    return s.rstrip(" .!?").strip()  # speech-to-text hears a rising "zoom in" as "Zoom in?"


def _quoted(s: str) -> str | None:
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'“":
        return s[1:-1]
    if len(s) >= 2 and s[0] == "“" and s[-1] == "”":
        return s[1:-1]
    return None


BROWSERS = frozenset(
    "safari|google chrome|arc|firefox|microsoft edge|brave browser|opera|vivaldi|chromium|orion|zen".split("|")
)
# Shortcuts by what people call them, compared after _bare() drops the filler
# words. macOS, and only ones that cannot send, delete or buy: the user's own
# words asked for exactly this, so the gate does not ask again (gate.ASKED_COMBOS).
_SHORTCUTS = {
    phrase: keys
    for phrases, keys in (
        ("back|go back|go back page|go back one page|navigate back", "cmd+["),
        ("forward|go forward|go forward page|navigate forward", "cmd+]"),
        ("reload|refresh|reload page|refresh page|reload tab|refresh tab", "cmd+r"),
        ("new tab|open new tab|open tab", "cmd+t"),
        (
            "reopen closed tab|reopen tab|reopen last tab|reopen last closed tab|restore tab|undo close tab",
            "cmd+shift+t",
        ),
        ("close tab|close page", "cmd+w"),
        ("new window|open new window|new document|new note|new file|create new document|create new note", "cmd+n"),
        ("minimize|minimise|minimize window|minimise window", "cmd+m"),
        ("hide|hide app|hide window|hide application", "cmd+h"),
        (
            "full screen|fullscreen|go full screen|make full screen|enter full screen|exit full screen|leave full screen"
            "|toggle full screen|make window full screen",
            "control+cmd+f",
        ),
        ("undo", "cmd+z"),
        ("redo", "cmd+shift+z"),
        ("copy|copy text|copy selection", "cmd+c"),
        ("paste|paste text", "cmd+v"),
        ("cut|cut text|cut selection", "cmd+x"),
        ("select all|select everything|select all text", "cmd+a"),
        ("copy everything|copy all", "cmd+a cmd+c"),
        ("save|save file|save document|save changes", "cmd+s"),
        ("find|find on page|search page", "cmd+f"),
        ("print|print page|print document", "cmd+p"),
        ("zoom in|zoom in bit|zoom in more|zoom in little|make text bigger|make text larger", "cmd+="),
        ("zoom out|zoom out bit|zoom out more|zoom out little|make text smaller", "cmd+-"),
        ("reset zoom|actual size|normal size|default zoom|zoom to 100|actual zoom", "cmd+0"),
        ("open preferences|open app settings|app settings|preferences|show preferences", "cmd+,"),
        ("escape|dismiss|hit escape|press escape", "escape"),
        ("enter|return", "return"),
        ("bold|make bold|bold text", "cmd+b"),
        ("italic|italics|make italic|make italics", "cmd+i"),
        ("underline|make underlined|underline text", "cmd+u"),
        ("delete last word|delete previous word|delete word", "option+delete"),
    )
    for phrase in phrases.split("|")
}
# Only where a browser is in front: elsewhere these keys mean something else.
_BROWSER_SHORTCUTS = {
    phrase: keys
    for phrases, keys in (
        ("make bigger|make larger|bigger", "cmd+="),  # elsewhere "this" may be a picture
        ("make smaller|smaller", "cmd+-"),
        ("bookmark|bookmark page|add bookmark|bookmark tab", "cmd+d"),
        ("last tab|go to last tab|switch to last tab", "cmd+9"),
        ("address bar|go to address bar|focus address bar", "cmd+l"),
        ("history|open history|show history", "cmd+y"),
    )
    for phrase in phrases.split("|")
}
_FILLER_WORDS = frozenset("the this that my current it a an its here them these those".split())
_ORDINAL = {w: i + 1 for i, w in enumerate("first second third fourth fifth sixth seventh eighth".split())}
_TAB_N = re.compile(r"^(?:(?:go|switch) to )?(?:tab (?:number )?([1-8])|(" + "|".join(_ORDINAL) + r") tab)$")
_EDGE = re.compile(
    r"^(?:scroll|go|jump|take me)(?: all way)?(?: back)?(?: (up|down))?(?: all way)?(?: to)?(?: very)?(?: (top|bottom|end|start|beginning))?(?: of page)?$"
)
EDGE_PAGES = 60.0  # "scroll to the bottom": farther than any ordinary page is long

_FIND_TEXT = re.compile(
    r"^(?:find|search(?:\s+for)?|look\s+for)\s+(.{1,60}?)\s+(?:on|in)\s+(?:this|the)\s+(?:page|document)$", re.I
)
_NOT_APPS = re.compile(r"\b(tabs?|windows?|pages?|links?|buttons?|bookmarks?|history|emails?|files?)\b", re.I)
_OPEN_VERB = re.compile(
    r"^(?:open(?:\s+up)?|launch|start|bring\s+up|show\s+me|switch\s+(?:over\s+)?to|go\s+(?:back\s+)?to)\s+(.+)$", re.I
)
_TLDS = "com|org|net|edu|gov|io|dev|ai|co|in|uk|us|ca|de|fr|eu|au|jp|me|tv|gg|xyz|info|so|to|fm|sh|news|blog|tech|store|online"
_SITE = re.compile(rf"^(?:https?://)?((?:[a-z0-9](?:[a-z0-9-]{{0,61}}[a-z0-9])?\.)+(?:{_TLDS}))(/[\w./~%-]*)?$", re.I)
_SEARCH_SITES = {
    "google": "https://www.google.com/search?q=",
    "web": "https://www.google.com/search?q=",
    "internet": "https://www.google.com/search?q=",
    "youtube": "https://www.youtube.com/results?search_query=",
    "wikipedia": "https://en.wikipedia.org/w/index.php?search=",
    "github": "https://github.com/search?q=",
    "amazon": "https://www.amazon.com/s?k=",
    "reddit": "https://www.reddit.com/search/?q=",
}
_SITES = "|".join(_SEARCH_SITES)
_WEB_SEARCH = (
    re.compile(rf"^search\s+(?:on\s+|the\s+)?(?P<site>{_SITES})\s+for\s+(?P<q>.+)$", re.I),
    re.compile(
        rf"^(?:search\s+(?:for\s+)?|look\s+up\s+|find\s+)(?P<q>.+?)\s+on\s+(?:the\s+)?(?P<site>{_SITES})$", re.I
    ),
    re.compile(r"^(?P<site>google)\s+(?P<q>.+)$", re.I),
)


def _bare(low: str) -> str:
    """The words that carry the command: "close this tab" -> "close tab"."""
    return " ".join(w for w in re.sub(r"[^\w\s.-]", " ", low).split() if w not in _FILLER_WORDS)


def _shortcut(low: str, front: str | None) -> Intent | None:
    """An app shortcut asked for by name (macOS)."""
    s = _bare(low)
    app = (front or "").casefold()
    keys = _SHORTCUTS.get(s)
    if keys is None and app in BROWSERS:
        keys = _BROWSER_SHORTCUTS.get(s)
        if m := _TAB_N.match(s):
            keys = f"cmd+{m.group(1) or _ORDINAL[m.group(2)]}"
    if keys is None and app and s in (f"minimize {app}", f"minimise {app}"):
        keys = "cmd+m"
    if keys is None and app and s == f"hide {app}":
        keys = "cmd+h"
    if keys is None and app and s in (f"quit {app}", f"close {app}", "quit", "quit app", "exit app", "close app"):
        keys = "cmd+q"  # not in gate.ASKED_COMBOS: the gate judges it like any other line
    if keys is None and app and app not in BROWSERS and s in ("close window", "close"):
        keys = "cmd+w"  # in a browser this closes one tab, not the window: the model asks or decides
    if keys is None:
        return None
    if " " in keys:
        return Intent("lines", text="\n".join(f"press {k}" for k in keys.split()))
    return Intent("press", keys=tuple(keys.split("+")))


def web_url(text: str) -> str | None:
    """The https address the user named or searched for, or None. Built only
    from the user's own request: a page or a model never reaches this."""
    from urllib.parse import quote_plus

    s = re.sub(r"\s+dot\s+", ".", _clean(text), flags=re.I)
    m = re.match(r"^(?:(?:open|go to|visit|take me to|load|pull up|navigate to)\s+)?(\S+)$", s, re.I)
    if m and (site := _SITE.match(m.group(1))):
        return f"https://{site.group(1).lower()}{site.group(2) or ''}"
    for pattern in _WEB_SEARCH:
        if m := pattern.match(s):
            query = m.group("q").strip().strip("\"“”'")
            url = _SEARCH_SITES[m.group("site").lower()] + quote_plus(query)
            return url if query and len(url) <= MAX_URL_CHARS else None
    return None


def match(
    text: str,
    *,
    last_scroll: tuple[float, int, int] | None = None,
    now: float | None = None,
    platform: str | None = None,
    front: str | None = None,
) -> Intent | None:
    """The instant command `text` asks for, or None (send it to the model).

    `last_scroll` is (time, dx, dy) of the last scroll that ran in this
    session; "again" and "a little more" match only within 15 s of it.
    `platform` (session.create; None: the brain's own OS): zoom uses ctrl off macOS.
    `front`: the name of the app in front; some shortcuts only fit a browser.
    """
    if not isinstance(text, str) or "\n" in text.strip() or len(text) > MAX_TYPE_CHARS + 16:
        return None
    s = _clean(text)
    if not s:
        return None
    low = s.lower()
    verb, _, rest = s.partition(" ")
    verb = verb.lower()
    rest = rest.strip()
    mac = resolve_platform(platform) == "macos"

    if mac and (hit := _shortcut(low, front)):
        return hit
    if mac and (url := web_url(s)):
        return Intent("open", text=url)
    edge = _EDGE.match(_bare(low))
    if edge and (edge.group(2) or ("all the way" in low and edge.group(1))):
        up = edge.group(2) in ("top", "start", "beginning") or (not edge.group(2) and edge.group(1) == "up")
        return Intent("scroll", pages=-EDGE_PAGES if up else EDGE_PAGES)

    if verb == "type" and rest:
        # "type hello and press enter": the gate still asks before Return
        # when it cannot tell what has focus.
        if (m := re.match(r"^(.+?),?\s+(?:and(?:\s+then)?|then)\s+(?:press|hit)\s+(?:enter|return)$", rest, re.I)) and (
            first := match(f"type {m.group(1)}", platform=platform)
        ):
            return Intent("lines", text=f"type {quote(first.text)}\npress return")
        q = _quoted(rest)
        if q is not None:
            body = q
        else:
            # Unquoted: literal text only when it does not read like a task
            # ("type a reply to Anna" goes to the model; quote it to type it).
            body = rest
            if _ARTICLE.match(body) or _TASKY.search(body):
                return None
        if not body or len(body) > MAX_TYPE_CHARS or "\n" in body or not body.isprintable():
            return None
        return Intent("type", text=body)

    # "switch to the next tab", "go to the next page" name no app.
    nav = re.sub(r"^(?:switch|go|move|keep scrolling|scroll) to ", "", _bare(low))
    if m := _TAB.match(nav):
        keys = ("control", "tab") if m.group(1) == "next" else ("control", "shift", "tab")
        return Intent("press", keys=keys)
    if re.fullmatch(r"(next|previous|prev) (page|screen)", nav):
        return Intent("scroll", pages=1.0 if nav.startswith("next") else -1.0)
    if m := re.fullmatch(r"(?:keep scrolling|keep going) (up|down)", low):
        return Intent("scroll", dy=(1 if m.group(1) == "down" else -1) * DEFAULT_NOTCHES * NOTCH_PX)
    if m := re.fullmatch(r"scroll (left|right)", nav):
        return Intent("scroll", dx=(1 if m.group(1) == "right" else -1) * DEFAULT_NOTCHES * NOTCH_PX)
    if mac and (m := _FIND_TEXT.match(s)):
        return Intent("lines", text=f"press cmd+f\ntype {quote(m.group(1).strip())}")

    if m := _OPEN_VERB.match(s):
        loose = verb != "open"  # "show me", "go to": an app only when short; not found goes to the model
        name = re.sub(r"^(the|my)\s+", "", m.group(1), flags=re.I).strip()
        name = re.sub(r"\s+(app|application)$", "", name, flags=re.I).strip()
        name = re.sub(r"\s+folder$", "", name, flags=re.I).strip()
        if (
            not name
            or len(name) > MAX_OPEN_CHARS
            or len(name.split()) > (3 if loose else 4)
            or not _OPEN_NAME.match(name)
            or _ARTICLE.match(name)
            or _TASKY.search(name)
            or _NOT_APPS.search(name)
            or name.lower() in {"tab", "window", "it", "this", "that", "up", "a new tab", "new tab", "over", "again"}
        ):
            return None
        return Intent("open", text=name)

    m = _SCROLL.match(low)
    if m:
        sign = 1 if m.group(1) == "down" else -1
        notches = DEFAULT_NOTCHES
        if m.group(2):
            notches = int(m.group(2))
            if not 1 <= notches <= MAX_NOTCHES:
                return None
        elif m.group(3):
            word = m.group(3)
            notches = 8 if "lot" in word else DEFAULT_NOTCHES if word == "more" else 1
        return Intent("scroll", dy=sign * notches * NOTCH_PX)

    m = _PAGE_SCROLL.match(low)
    if m:
        sign = 1 if m.group(1) == "down" else -1
        if m.group(2):
            return Intent("scroll", pages=sign * 0.5)
        n = _NUM.get(m.group(3)) or int(m.group(3))
        if not 1 <= n <= MAX_PAGES:
            return None
        return Intent("scroll", pages=float(sign * n))

    m = _PAGE_KEY.match(low)
    if m:
        return Intent("scroll", pages=1.0 if m.group(1) == "down" else -1.0)

    if _ANOTHER_PAGE.match(low):
        if last_scroll is not None and now is not None:
            t, dx, dy = last_scroll
            if 0 <= now - t <= REPEAT_WINDOW_S and (dx or dy):
                return Intent("repeat", dx=dx, dy=dy)
        if low.startswith("another") and "page" not in low and "screen" not in low:
            return None  # a bare "another" means nothing without a scroll just before
        return Intent("scroll", pages=1.0)

    m = _TAB.match(low)
    if m:
        keys = ("control", "tab") if m.group(1) == "next" else ("control", "shift", "tab")
        return Intent("press", keys=keys)

    m = _ZOOM.match(low)
    if m:
        shortcut = "cmd" if resolve_platform(platform) == "macos" else "control"  # ctrl on Windows and Linux
        return Intent("press", keys=(shortcut, "=") if m.group(1) == "in" else (shortcut, "-"))

    if verb in ("press", "hit") and rest:
        chord = re.sub(r"^(the\s+)", "", rest, flags=re.I)
        chord = re.sub(r"\s+(key|keys)$", "", chord, flags=re.I).strip()
        chord = re.sub(r"\s+arrow$", "", chord, flags=re.I)
        words = chord.replace("+", " ").split()
        if not words or len(words) > 5:
            return None
        keys = parse_combo("+".join(words))
        if keys is None:
            return None
        return Intent("press", keys=tuple(keys))

    m = _CLICK.match(low)
    if m:
        word = re.sub(r"[\s-]", "", m.group(1))  # same separators _CLICK accepts (tab, nbsp)
        if word == "doubleclick":
            return Intent("click", count=2)
        if word == "rightclick":
            return Intent("click", button="right")
        return Intent("click")

    m = _REPEAT.match(low)
    if m and last_scroll is not None and now is not None:
        t, dx, dy = last_scroll
        if 0 <= now - t <= REPEAT_WINDOW_S and (dx or dy):
            return Intent("repeat", dx=dx, dy=dy, scale=0.5 if m.group(2) else 1.0)
    return None


def _scaled(v: int, k: float) -> int:
    """`v` times `k`, at least one 40 px line, same direction."""
    if not v:
        return 0
    return int(math.copysign(max(40, round(abs(v) * k)), v))


def plan(intent: Intent, width: int, height: int, pointer: tuple[int, int] | None = None) -> list[str]:
    """Command lines for `intent` on a frame of `width` x `height` pixels.

    `pointer` is the user's pointer in that frame's pixels, or None when it
    is unknown or outside the frame. Scrolls land at the pointer when known
    (the pointer then does not jump), else at the frame centre. A click
    needs the pointer.
    """
    if width <= 0 or height <= 0:
        raise InstantError("no screen frame yet")
    if pointer is not None and not (0 <= pointer[0] < width and 0 <= pointer[1] < height):
        pointer = None
    x, y = pointer if pointer is not None else (width // 2, height // 2)
    k = intent.kind
    if k == "scroll":
        dy = intent.dy
        if intent.pages:
            dy = int(math.copysign(max(NOTCH_PX, round(abs(intent.pages) * height * PAGE_FRACTION)), intent.pages))
        return [f"scroll {x} {y} {intent.dx} {dy}"]
    if k == "repeat":
        return [f"scroll {x} {y} {_scaled(intent.dx, intent.scale)} {_scaled(intent.dy, intent.scale)}"]
    if k == "seq":
        return [line for part in intent.parts for line in plan(part, width, height, pointer)]
    if k == "lines":  # match_elements: already command lines
        return intent.text.split("\n")
    if k == "press":
        return ["press " + "+".join(intent.keys)]
    if k == "type":
        return ["type " + quote(intent.text)]
    if k == "open":
        return ["open " + quote(intent.text)]
    if k == "click":
        if pointer is None:
            raise InstantError(
                "Point at what to click, then hold the talk keys and say “click”: "
                "the pointer is not over the screen Glide sees."
            )
        if intent.count == 2:
            return [f"double {x} {y}"]
        return [f"click {x} {y}" + (" right" if intent.button == "right" else "")]
    raise InstantError(f"unknown instant command {k!r}")


# ------------------------------------------------- named elements, no model
# "click the Learn more link", "type Alex in the Name field, then press Save":
# when every part names exactly one element of the table the app sent, the
# request needs no model. Anything unclear returns None and the model plans it.
_PREFIX = re.compile(r"^(?:in|on)\s+[^,]{1,60},\s*", re.I)
_SPLIT = re.compile(r"\s*(?:,\s*(?:and\s+)?then|\band then\b|\bthen\b|,\s*and\b|\band\b)\s*", re.I)
_PRESS_EL = re.compile(
    r"^(?:click|press|tap|hit|select|choose|tick|check|toggle)\s+(?:on\s+)?(?:the\s+|its\s+)?(.+?)"
    r"(?:\s+(?:button|link|tab|checkbox|check box|switch|menu|item))?$",
    re.I,
)
_TYPE_EL = re.compile(
    r"^(?:type|enter|write|put)\s+(.+?)\s+(?:in|into|in to)\s+(?:the\s+)?(.+?)(?:\s+(?:text\s+)?(?:field|box|input))?$",
    re.I,
)
_CONTINUE_TYPE = re.compile(
    r"^(.+?)\s+(?:in|into|in to)\s+(?:the\s+)?(.+?)(?:\s+(?:text\s+)?(?:field|box|input))?$", re.I
)
_PRESS_ROLES = frozenset(
    {"button", "link", "checkbox", "radiobutton", "menuitem", "menubutton", "popupbutton", "tab", "disclosuretriangle"}
)
_TEXT_ROLES = frozenset({"textfield", "textarea", "searchfield", "combobox"})


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9 ]+", "", name.casefold()).strip()


def _one(name: str, table, roles: frozenset[str]) -> int | None:
    """The single element of `roles` called `name`: an exact name first, else
    the only one whose name starts with it. None when none or several fit."""
    from .commands import element_name, element_role

    want = _norm(name)
    if not want:
        return None
    named = [(n, _norm(element_name(el))) for n, el in table.elements.items() if element_role(el) in roles]
    exact = [n for n, have in named if have == want]
    if len(exact) == 1:
        return exact[0]
    if exact:
        return None
    close = [n for n, have in named if have.startswith(want + " ")]
    if not close and " " in want:  # two words or more: "sign in" is in "Continue to sign in"
        close = [n for n, have in named if f" {want} " in f" {have} "]
    return close[0] if len(close) == 1 else None


_SEARCH_APP = re.compile(r"^(?:search|look)\s+for\s+(.{1,80})$", re.I)


def _search_lines(query: str, table) -> list[str] | None:
    """ "search for X" in an app or page with exactly one search field."""
    from .commands import element_name, element_role

    if _TASKY.search(query) or _ARTICLE.match(query):
        return None  # "... and open the first", "a cheap flight": more than a query
    fields = [
        n
        for n, el in table.elements.items()
        if element_role(el) == "searchfield"
        or (element_role(el) in _TEXT_ROLES and re.search(r"\bsearch\b", element_name(el) or "", re.I))
    ]
    go = _one("Search", table, frozenset({"button"}))
    if len(fields) != 1 or go is None:
        return None  # without a Search button it takes Return, and the gate asks before that: let the model look
    return [f"type #{fields[0]} {quote(_quoted(query) or query)}", f"press #{go}"]


def match_elements(text: str, table) -> list[str] | None:
    """Command lines for a request made only of named presses and typing, or
    None. `table` is the element table for the current frame (may be None)."""
    if table is None or not getattr(table, "elements", None) or len(text) > 300 or "\n" in text:
        return None
    s = _PREFIX.sub("", _clean(text))
    whole = _PRESS_EL.match(s)
    if whole and (n := _one(whole.group(1), table, _PRESS_ROLES)) is not None:
        return [f"press #{n}"]  # "press Terms and Conditions" is one name
    if m := _SEARCH_APP.match(s):
        return _search_lines(m.group(1), table)
    lines: list[str] = []
    typing = False
    for part in (p for p in _SPLIT.split(s) if p):
        m = _TYPE_EL.match(part) or (typing and _CONTINUE_TYPE.match(part))  # "... and Pune in the City field"
        if m:
            n = _one(m.group(2), table, _TEXT_ROLES)
            said = m.group(1).strip()
            words = _quoted(said) or re.sub(r"^the (?:words?|text|phrase|name|number)\s+", "", said, flags=re.I)
            if n is None or not words or (words == said and _ARTICLE.match(words)):
                return None  # "a reply to Anna", "my address": something to work out, not to type
            words = words.strip("\"“”'")
            lines.append(f"type #{n} {quote(words)}")
            typing = True
            continue
        typing = False
        m = _PRESS_EL.match(part)
        n = _one(m.group(1), table, _PRESS_ROLES) if m else None
        if n is None:
            return None
        lines.append(f"press #{n}")
    return lines or None


_NAMED_APP = re.compile(
    r"\b(?:[Ii]n|[Uu]sing|[Ii]nside)\s+(?:the\s+)?(?:([A-Z][\w.+-]*(?:\s+[A-Z][\w.+-]*){0,2})(?:\s+app\b)?|([a-z]\w*(?:\s+[a-z]\w*)?)\s+app\b)"
)


def named_app(text: str) -> str | None:
    """The app a request says it is about: "in Calculator, work out ...",
    "find the note in the notes app". Only a candidate ("in Paris" gives one
    too): the client says whether an app by that name exists."""
    m = _NAMED_APP.search(text)
    return (m.group(1) or m.group(2)).rstrip(".") if m else None


_BREATH = re.compile(r"(?<=[.!?;])\s+|\s*,?\s*\b(?:and then|then)\b\s*", re.I)
_BREATH_AND = re.compile(_BREATH.pattern + r"|\s*,?\s*\band\b\s*|\s*,\s*", re.I)


def match_sequence(text: str, *, front: str | None = None, platform: str | None = None) -> Intent | None:
    """A request made of one to four instant commands ("Minimize. Scroll
    down.", "reload and scroll down"). None when any part is not instant: the
    model then plans the whole request."""
    if len(text) > 200:
        return None
    for breath in (_BREATH, _BREATH_AND):
        parts = [p for p in breath.split(text.strip()) if p and p.strip()]
        if not 1 <= len(parts) <= 4:
            continue
        intents = [match(p, platform=platform, front=front) for p in parts]
        # "again" and "click" need the last scroll or the pointer of their own
        # turn. An app or page takes a moment to come up: nothing may follow it.
        if any(i is None or i.kind in ("repeat", "click") for i in intents) or any(
            i.kind == "open" for i in intents[:-1]
        ):
            continue
        return intents[0] if len(intents) == 1 else Intent("seq", parts=tuple(intents))
    return None


def pointer_in_frame(gx: float, gy: float, frame, displays: dict) -> tuple[int, int] | None:
    """Global Quartz point -> pixels of `frame`, or None when outside it.

    A cropped frame (target-app capture) carries `region` [x, y, w, h] in
    global points; a whole-display frame maps through its display's origin
    and size from `session.create`.
    """
    if not (isinstance(gx, (int, float)) and isinstance(gy, (int, float)) and math.isfinite(gx) and math.isfinite(gy)):
        return None
    region = frame.meta.get("region")
    if isinstance(region, list) and len(region) == 4 and all(isinstance(v, (int, float)) for v in region):
        ox, oy, w_pt, h_pt = region
    else:
        d = displays.get(frame.meta.get("display"))
        if not d:
            return None
        try:
            ox, oy = float(d["origin"][0]), float(d["origin"][1])
            w_pt, h_pt = float(d["width_pt"]), float(d["height_pt"])
        except (KeyError, IndexError, TypeError, ValueError):
            return None
    if not (w_pt > 0 and h_pt > 0):
        return None
    lx, ly = gx - ox, gy - oy
    if not (0 <= lx < w_pt and 0 <= ly < h_pt):
        return None
    return int(lx * frame.width / w_pt), int(ly * frame.height / h_pt)
