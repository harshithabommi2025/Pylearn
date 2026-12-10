import pylearn.llm
from pylearn.llm import LLMSettings, complete
from pylearn.tutor import answer_question, resolve_topic

NO_AI = LLMSettings(use_ollama=False)
GROQ = LLMSettings(groq_api_key="gsk_test", use_ollama=False)


def test_builtin_answer_needs_no_ai():
    res = answer_question("What's the difference between break and continue?", {}, NO_AI)
    assert res["source"] == "kb" and res["learn"]


def test_unknown_question_without_ai_points_to_lessons():
    res = answer_question("how do decorators wrap functions", {}, NO_AI)
    assert res["source"] in ("related", "kb")


def test_ai_answer_via_groq(monkeypatch):
    lesson = "## L\nA decorator wraps a function.\n## E\n```python\n@d\ndef f(): ...\n```\n## A\nGift wrap.\n## R\nReturn the wrapper.\n## N\nForgetting to return."
    monkeypatch.setattr(pylearn.llm, "_groq", lambda key, prompt, max_tokens: lesson)
    res = answer_question("how do decorators wrap functions", {}, GROQ)
    assert res["source"] == "ai" and res["llm"] == "groq" and res["learn"]["R"] == "Return the wrapper."


def test_offtopic_detected(monkeypatch):
    monkeypatch.setattr(pylearn.llm, "_groq", lambda key, prompt, max_tokens: "NOT_PYTHON")
    assert answer_question("best pizza in town", {}, GROQ)["source"] == "offtopic"


def test_known_topic_resolves_without_ai():
    assert resolve_topic("recursion", {}, NO_AI) == {"kind": "known", "id": "T05"}


def test_complete_reports_groq_errors_and_falls_through(monkeypatch):
    def boom(key, prompt, max_tokens):
        raise RuntimeError("bad key")
    monkeypatch.setattr(pylearn.llm, "_groq", boom)
    res = complete("hi", GROQ)
    assert res.text is None and "bad key" in res.errors[0]
