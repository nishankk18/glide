"""The planner context: the same lines in an order a local model can cache."""

from glide.brain.prompt import build_context
from glide.types import Frame


def test_stable_first_keeps_every_line_and_moves_the_changing_ones_last():
    f = Frame(jpeg=b"", width=1280, height=800, t=1.5, seq=3)
    confirmed = 'type #1 "Jev" (ok)'
    kw = dict(task="Search for Jev", frame=f, turn=2, max_turns=6, held="none", confirmed=[confirmed], feedback=[])
    kw.update(hints=["Mode: background. You act inside app windows."], elements=['#1 textfield "Search" = "Jev"'])
    plain, stable = build_context(**kw), build_context(**kw, stable_first=True)
    assert sorted(plain.split("\n")) == sorted(stable.split("\n"))  # same lines, another order
    lines = stable.split("\n")
    assert lines[0] == "Task: Search for Jev"
    assert lines[1].startswith("Mode: background")
    assert lines[-1].startswith("Turn 2 of 6")
    assert lines.index("Confirmed commands: " + confirmed) > 1


def test_a_local_models_instructions_are_saved_for_the_next_start(tmp_path):
    from glide.providers.openai_compatible import _prime_file, remember_prompt

    remember_prompt("bonsai-2:27b", "instructions v1", str(tmp_path))
    remember_prompt("bonsai-2:27b", "instructions v2", str(tmp_path))
    assert _prime_file("bonsai-2:27b", str(tmp_path)).read_text() == "instructions v2"
    assert _prime_file("a/b:c", str(tmp_path)).name == "prime-a-b-c.txt"  # a model name never makes a path
