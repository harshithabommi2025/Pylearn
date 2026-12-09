from pylearn.prompts import build_prompt, build_qa_prompt, parse_lesson, tone_for


def test_tone_depends_on_profile():
    assert "simple language" in tone_for({"level": "complete beginner", "confidence": 1})
    assert "gently" in tone_for({"level": "intermediate", "confidence": 1})
    assert "gently" not in tone_for({"level": "intermediate", "confidence": 5})


def test_build_prompt_includes_code_and_findings():
    p = build_prompt("print(x)", [{"line": 1, "message-id": "E0602", "message": "Undefined variable 'x'"}],
                     {"level": "some experience"}, "Variables")
    assert "print(x)" in p and "E0602" in p and "C — Cause" in p


def test_qa_prompt_mentions_lesson():
    p = build_qa_prompt("what is a list?", [], {}, {"title": "Lists"})
    assert "Lists" in p and "## L" in p


def test_parse_lesson_roundtrip():
    text = "## L\nlabel\n## E\n```python\nx=1\n```\n## A\nanalogy\n## R\nrule\n## N\nnote\n## CODE\n```python\nprint(1)\n```"
    learn, code = parse_lesson(text)
    assert learn["L"] == "label" and learn["N"] == "note"
    assert code == "print(1)\n"


def test_parse_lesson_rejects_malformed():
    assert parse_lesson("just some text") == (None, None)
