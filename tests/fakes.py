"""A scripted stand-in for anthropic.Anthropic, so the agent loop can be tested offline."""
from types import SimpleNamespace as NS


def text(t):
    return NS(type="text", text=t)


def tool(name, args, id_):
    return NS(type="tool_use", name=name, input=args, id=id_)


def reply(*blocks, stop=None):
    stop = stop or ("tool_use" if any(b.type == "tool_use" for b in blocks) else "end_turn")
    return NS(content=list(blocks), stop_reason=stop, usage=NS(input_tokens=100, output_tokens=20))


class FakeClient:
    def __init__(self, script):
        self.script = list(script)
        self.calls = []
        self.beta = NS(messages=NS(create=self._create))

    def _create(self, **kwargs):
        kwargs = dict(kwargs, messages=list(kwargs.get("messages", [])))   # snapshot
        self.calls.append(kwargs)
        return self.script.pop(0)
