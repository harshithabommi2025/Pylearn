from fakes import FakeClient, reply, text, tool

from pylearn.agent import feedback_markdown, review

BUGGY = "def square(n):\n    print(n * n)\n\nresult = square(4)\nprint(result + 1)\n"
FIXED = "def square(n):\n    return n * n\n\nresult = square(4)\nprint(result + 1)\n"


def feedback(fixed_code):
    return {"summary": "Nice try!", "fixed_code": fixed_code, "next_step": "Try cube().",
            "related_lesson_id": "M06",
            "issues": [{"line": 2, "concept": "return vs print", "kind": "crash",
                        "cause": "print shows a value but does not send it back",
                        "output": "TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'",
                        "demo": "x = print(4)", "edit": "return n * n"}]}


def test_agent_uses_tools_then_submits_verified_fix():
    client = FakeClient([
        reply(text("Let me run it."), tool("run_code", {"code": BUGGY, "stdin": ""}, "t1")),
        reply(tool("search_lessons", {"query": "return vs print"}, "t2")),
        reply(tool("submit_feedback", feedback(FIXED), "t3")),
    ])
    result = review(BUGGY, "return the square", {"level": "complete beginner"}, client)
    assert result.stop == "submitted"
    assert result.fix_verified is True
    assert [s.tool for s in result.steps] == ["run_code", "search_lessons", "verify_fix"]
    assert "crashed: TypeError on line 5" in result.steps[0].summary
    # every tool_use got a matching tool_result in the next request
    last = client.calls[-1]["messages"]
    assert last[-1]["content"][0]["tool_use_id"] == "t2"
    md = feedback_markdown(result.feedback, result.fix_verified)
    assert "C — Cause" in md and "ran this corrected version" in md


def test_agent_is_asked_to_repair_a_broken_fix():
    client = FakeClient([
        reply(tool("submit_feedback", feedback(BUGGY), "t1")),      # "fix" still crashes
        reply(tool("submit_feedback", feedback(FIXED), "t2")),
    ])
    result = review(BUGGY, "", {}, client)
    repair_msg = client.calls[1]["messages"][-1]["content"][0]
    assert repair_msg["is_error"] is True and "still fails" in repair_msg["content"]
    assert result.fix_verified is True and result.stop == "submitted"


def test_agent_nudged_once_when_it_forgets_to_submit():
    client = FakeClient([
        reply(text("Your code looks fine.")),
        reply(text("Really fine.")),
    ])
    result = review("print(1)\n", "", {}, client)
    assert result.stop == "no_submit" and result.feedback is None


def test_agent_handles_refusal_and_api_errors():
    assert review("x", "", {}, FakeClient([reply(text(""), stop="refusal")])).stop == "refusal"

    class Boom(FakeClient):
        def _create(self, **kwargs):
            raise RuntimeError("network down")
    assert review("x", "", {}, Boom([])).stop == "error"


def test_request_shape():
    client = FakeClient([reply(tool("submit_feedback", feedback(FIXED), "t1"))])
    review(BUGGY, "", {"level": "intermediate"}, client)
    call = client.calls[0]
    assert {t["name"] for t in call["tools"]} == {"run_code", "run_pylint", "search_lessons", "submit_feedback"}
    assert all(t["strict"] for t in call["tools"])
    assert "tool_choice" not in call                     # forced tool choice is not allowed on this model
    assert call["fallbacks"] == "default"
    assert "  2 |     print(n * n)" in call["messages"][0]["content"]
