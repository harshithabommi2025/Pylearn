"""The Groq adapter translates between content-block and OpenAI-style messages, offline."""
from types import SimpleNamespace as NS

from pylearn.agent import TOOLS, review
from pylearn.groq_agent import GroqAgentClient, _messages, _tools


class FakeResponse:
    def __init__(self, data, status=200, headers=None):
        self._data, self.status_code, self.headers = data, status, headers or {}
        self.ok = status < 400
        self.text = str(data)

    def json(self):
        return self._data


class FakeSession:
    def __init__(self, replies):
        self.replies = list(replies)
        self.bodies = []

    def post(self, url, json=None, **_):
        self.bodies.append(json)
        return self.replies.pop(0)


def chat(content=None, calls=None, finish="stop"):
    msg = {"role": "assistant", "content": content}
    if calls:
        msg["tool_calls"] = [{"id": i, "type": "function",
                              "function": {"name": n, "arguments": a}} for i, n, a in calls]
        finish = "tool_calls"
    return FakeResponse({"choices": [{"message": msg, "finish_reason": finish}],
                         "usage": {"prompt_tokens": 50, "completion_tokens": 10}})


def test_tools_become_functions():
    fns = _tools(TOOLS)
    assert [f["function"]["name"] for f in fns] == [t["name"] for t in TOOLS]
    assert fns[0]["function"]["parameters"] == TOOLS[0]["input_schema"]


def test_tool_results_become_tool_messages():
    assistant = [NS(type="text", text="Let me run it."),
                 NS(type="tool_use", id="c1", name="run_code", input={"code": "x", "stdin": ""})]
    results = [{"type": "tool_result", "tool_use_id": "c1", "content": "boom", "is_error": True}]
    out = _messages("sys", [{"role": "user", "content": "hi"},
                            {"role": "assistant", "content": assistant},
                            {"role": "user", "content": results}])
    assert out[0] == {"role": "system", "content": "sys"}
    assert out[2]["tool_calls"][0]["function"]["name"] == "run_code"
    assert out[3] == {"role": "tool", "tool_call_id": "c1", "content": "ERROR: boom"}


def test_full_review_runs_on_the_adapter():
    code = "def add(a, b):\n    print(a + b)\n\nprint(add(2, 3))\n"
    fixed = "def add(a, b):\n    return a + b\n\nprint(add(2, 3))\n"
    submit = ('{"summary": "Close!", "issues": [{"line": 2, "concept": "return vs print", '
              '"kind": "logic", "cause": "c", "output": "o", "demo": "d", "edit": "e"}], '
              '"fixed_code": ' + __import__("json").dumps(fixed) + ', "next_step": "n", '
              '"related_lesson_id": "M06"}')
    session = FakeSession([
        chat(calls=[("c1", "run_code", '{"code": "print(1)", "stdin": ""}')]),
        chat(calls=[("c2", "submit_feedback", submit)]),
    ])
    client = GroqAgentClient("test-key", session=session)
    result = review(code, "Return the sum.", {"level": "beginner"}, client)
    assert result.stop == "submitted"
    assert result.fix_verified is True
    assert result.feedback["issues"][0]["line"] == 2
    assert [s.tool for s in result.steps] == ["run_code", "verify_fix"]
    # the second request carried the tool result back as a "tool" message
    assert session.bodies[1]["messages"][-1]["role"] == "tool"


def test_waits_and_retries_on_rate_limit(monkeypatch):
    monkeypatch.setattr("pylearn.groq_agent.time.sleep", lambda s: None)
    session = FakeSession([FakeResponse({}, 429, {"retry-after": "2"}), chat(content="hello")])
    reply = GroqAgentClient("k", session=session).beta.messages.create(messages=[
        {"role": "user", "content": "hi"}])
    assert reply.content[0].text == "hello" and reply.stop_reason == "end_turn"
