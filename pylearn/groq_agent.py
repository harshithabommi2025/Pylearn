"""Run PyLearn's review agent on Groq's free API instead of Claude.

The agent loop in ``agent.py`` speaks the Claude Messages API format. This
module is a small adapter: it has the same ``client.beta.messages.create(...)``
method, translates the request into Groq's OpenAI-style chat format (tools
become "functions", tool results become "tool" messages), and translates the
reply back into Claude-style content blocks. So the same loop, the same tools
and the same fix check run on either backend, and the evaluation compares them
fairly.

Groq's free tier has a per-minute token limit, so on HTTP 429 the adapter waits
for the time Groq asks for and tries again. Open models sometimes write a
malformed tool call (Groq answers 400 "tool_use_failed"); the adapter simply
asks again, up to three times.
"""
from __future__ import annotations

import json
import os
import time
from types import SimpleNamespace as NS

import requests

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_AGENT_MODEL = os.environ.get("PYLEARN_GROQ_AGENT_MODEL", "openai/gpt-oss-120b")
MAX_OUTPUT_TOKENS = 3000            # keeps each request under the free tier's 8k tokens/minute
MAX_WAITS = 8


def _tools(tools: list[dict]) -> list[dict]:
    return [{"type": "function",
             "function": {"name": t["name"], "description": t["description"],
                          "parameters": t["input_schema"]}} for t in tools]


def _messages(system: str, messages: list[dict]) -> list[dict]:
    """Claude-format conversation -> OpenAI-format conversation."""
    out = [{"role": "system", "content": system}] if system else []
    for m in messages:
        content = m["content"]
        if isinstance(content, str):
            out.append({"role": m["role"], "content": content})
        elif m["role"] == "assistant":
            text = "".join(b.text for b in content if b.type == "text")
            calls = [{"id": b.id, "type": "function",
                      "function": {"name": b.name, "arguments": json.dumps(b.input)}}
                     for b in content if b.type == "tool_use"]
            msg = {"role": "assistant", "content": text or None}
            if calls:
                msg["tool_calls"] = calls
            out.append(msg)
        else:                                   # a user turn holding tool results
            for r in content:
                body = r["content"]
                if r.get("is_error"):
                    body = "ERROR: " + body
                out.append({"role": "tool", "tool_call_id": r["tool_use_id"], "content": body})
    return out


def _parse_args(raw: str) -> dict:
    try:
        args = json.loads(raw or "{}")
    except json.JSONDecodeError:
        return {}
    return args if isinstance(args, dict) else {}


class GroqAgentClient:
    """Looks like ``anthropic.Anthropic`` to ``agent.review``; calls Groq underneath."""

    def __init__(self, api_key: str, model: str = GROQ_AGENT_MODEL, reasoning_effort: str = "medium",
                 session: requests.Session | None = None):
        self.api_key = api_key
        self.model = model
        self.reasoning_effort = reasoning_effort
        self.http = session or requests.Session()
        self.beta = NS(messages=NS(create=self._create))

    def _post(self, body: dict) -> dict:
        bad_calls = 0
        for _ in range(MAX_WAITS):
            r = self.http.post(GROQ_URL, json=body, timeout=120,
                               headers={"Authorization": f"Bearer {self.api_key}"})
            if r.status_code == 429:
                wait = float(r.headers.get("retry-after") or 10)
                if wait > 600:                  # the daily limit is used up: stop, don't hang
                    raise RuntimeError(f"Groq daily limit reached (retry in {wait / 3600:.1f} h)")
                time.sleep(min(wait, 90) + 1)
                continue
            if r.status_code == 400 and "tool_use_failed" in r.text and bad_calls < 3:
                bad_calls += 1          # the model wrote a malformed tool call: ask again
                continue
            if not r.ok:
                raise RuntimeError(f"Groq API error {r.status_code}: {r.text[:300]}")
            return r.json()
        raise RuntimeError("Groq kept rate-limiting the request")

    def _create(self, *, system: str = "", tools: list | None = None, messages: list, **_ignored):
        body = {"model": self.model, "messages": _messages(system, messages),
                "max_tokens": MAX_OUTPUT_TOKENS, "temperature": 0.2}
        if tools:
            body["tools"] = _tools(tools)
        if self.model.startswith("openai/gpt-oss"):
            body["reasoning_effort"] = self.reasoning_effort
        data = self._post(body)

        choice = data["choices"][0]
        msg = choice["message"]
        blocks = []
        if msg.get("content"):
            blocks.append(NS(type="text", text=msg["content"]))
        for call in msg.get("tool_calls") or []:
            blocks.append(NS(type="tool_use", id=call["id"], name=call["function"]["name"],
                             input=_parse_args(call["function"].get("arguments"))))
        stop = "tool_use" if any(b.type == "tool_use" for b in blocks) else {
            "length": "max_tokens"}.get(choice.get("finish_reason"), "end_turn")
        usage = data.get("usage") or {}
        return NS(content=blocks, stop_reason=stop,
                  usage=NS(input_tokens=usage.get("prompt_tokens", 0),
                           output_tokens=usage.get("completion_tokens", 0)))
