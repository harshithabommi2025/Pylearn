from fakes import FakeClient, reply, text

from pylearn.llm import LLMSettings, complete
from pylearn.tutor import answer_question, resolve_topic

NO_AI = LLMSettings(use_ollama=False)


def test_builtin_answer_needs_no_ai():
    res = answer_question("What's the difference between break and continue?", {}, NO_AI)
    assert res["source"] == "kb" and res["learn"]


def test_unknown_question_without_ai_points_to_lessons():
    res = answer_question("how do decorators wrap functions", {}, NO_AI)
    assert res["source"] in ("related", "kb")


def test_ai_answer_via_claude():
    lesson = "## L\nA decorator wraps a function.\n## E\n```python\n@d\ndef f(): ...\n```\n## A\nGift wrap.\n## R\nReturn the wrapper.\n## N\nForgetting to return."
    client = FakeClient([reply(text(lesson))])
    res = answer_question("how do decorators wrap functions", {}, NO_AI, claude_client=client)
    assert res["source"] == "ai" and res["llm"] == "claude" and res["learn"]["R"] == "Return the wrapper."


def test_offtopic_detected():
    client = FakeClient([reply(text("NOT_PYTHON"))])
    assert answer_question("best pizza in town", {}, NO_AI, claude_client=client)["source"] == "offtopic"


def test_known_topic_resolves_without_ai():
    assert resolve_topic("recursion", {}, NO_AI) == {"kind": "known", "id": "T05"}


def test_complete_reports_claude_errors_and_falls_through():
    class Boom(FakeClient):
        def _create(self, **kwargs):
            raise RuntimeError("bad key")
    res = complete("hi", NO_AI, claude_client=Boom([]))
    assert res.text is None and "bad key" in res.errors[0]
