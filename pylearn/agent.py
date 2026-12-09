"""The PyLearn review agent: an LLM (Claude, or a free model on Groq) investigates a student's code with tools,
then explains each problem in the C.O.D.E. format.

Why an agent and not a single prompt?
pylint only sees *style and static* problems. Many beginner bugs are logic
bugs (an off-by-one loop, a function that prints instead of returning) that
only show up when the code runs. The agent decides for itself when to run the
code, when to lint it and when to look up the matching lesson, and it must
prove its corrected version works before the student sees it.

Loop (a manual tool-use loop on the Claude Messages API):

    student code ──► Claude ──► tool call? ──yes──► run tool, send result back ──┐
                        ▲                                                         │
                        └─────────────────────────────────────────────────────────┘
                     submit_feedback ──► harness re-runs the corrected code
                                         ├─ passes  → show C.O.D.E. feedback
                                         └─ fails   → tell Claude, it repairs (1 retry)
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from .analysis import analyze_code, run_code
from .llm import CLAUDE_MODEL, FALLBACK_BETA
from .prompts import tone_for
from .retrieval import search_kb

AGENT_EFFORT = "medium"
MAX_TURNS = 10
MAX_FIX_RETRIES = 1

TOOLS = [
    {
        "name": "run_code",
        "description": (
            "Run a Python program in a fresh process (5 second limit) and return its stdout, "
            "stderr, and the exception type and line if it crashed. Use it to see what the "
            "student's code really does, and to test a corrected version before you submit it."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "The full Python program to run."},
                "stdin": {"type": "string",
                          "description": "Text to feed to input() calls, one answer per line. "
                                         "Use an empty string if the program reads no input."},
            },
            "required": ["code", "stdin"],
            "additionalProperties": False,
        },
    },
    {
        "name": "run_pylint",
        "description": (
            "Run pylint with PyLearn's beginner rule set (syntax errors, undefined names, "
            "unused variables, missing arguments, and similar) and return its findings."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {"code": {"type": "string"}},
            "required": ["code"],
            "additionalProperties": False,
        },
    },
    {
        "name": "search_lessons",
        "description": (
            "Search PyLearn's own lessons and FAQ for a concept (for example 'return vs print' "
            "or 'NameError'). Returns the best-matching lessons with their id, so feedback can "
            "point the student to the right lesson and use the same vocabulary."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
            "additionalProperties": False,
        },
    },
    {
        "name": "submit_feedback",
        "description": (
            "Submit the final feedback for the student. Call this exactly once, at the end. "
            "List one issue per real problem (an empty list if the code is correct). "
            "fixed_code must be the student's whole program with every issue corrected and "
            "nothing else changed; it is run again before the student sees it."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "summary": {"type": "string",
                            "description": "One or two encouraging sentences on how the attempt went."},
                "issues": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "line": {"type": "integer",
                                     "description": "Line number in the student's code (1-based)."},
                            "concept": {"type": "string",
                                        "description": "Short name of the concept, e.g. 'return vs print'."},
                            "kind": {"type": "string", "enum": ["crash", "logic", "style"]},
                            "cause": {"type": "string", "description": "C: what mistake triggered this."},
                            "output": {"type": "string",
                                       "description": "O: what Python actually did (the error or wrong output)."},
                            "demo": {"type": "string",
                                     "description": "D: a 2-4 line snippet showing where it goes wrong."},
                            "edit": {"type": "string",
                                     "description": "E: the corrected lines and why they work."},
                        },
                        "required": ["line", "concept", "kind", "cause", "output", "demo", "edit"],
                        "additionalProperties": False,
                    },
                },
                "fixed_code": {"type": "string"},
                "next_step": {"type": "string",
                              "description": "One small thing to try next to deepen understanding."},
                "related_lesson_id": {"type": "string",
                                      "description": "Id of the most relevant PyLearn lesson (e.g. M06), "
                                                     "or an empty string."},
            },
            "required": ["summary", "issues", "fixed_code", "next_step", "related_lesson_id"],
            "additionalProperties": False,
        },
    },
]


def system_prompt(profile: dict) -> str:
    level = profile.get("level", "beginner")
    topics = profile.get("topics", "basic Python")
    return f"""You are PyLearn's code-review tutor. You help a {level} Python programmer understand
what their code really does. They already know: {topics}. {tone_for(profile)}

Use your tools to find out what the code does before you explain anything: run it, lint it,
and check the lessons for the matching concept. Look for logic mistakes too, not only crashes:
compare what the program prints with what the task asks for.

Explain every real problem with C.O.D.E.:
C (Cause) the concept or mistake behind it; O (Output) what Python actually did;
D (Demo) a tiny snippet showing where it goes wrong; E (Edit) the corrected lines and why they work.

Do not invent problems. Clean code gets an empty issues list and specific praise.
Before you finish, run your corrected program to make sure it works, then call submit_feedback once."""


@dataclass
class AgentStep:
    tool: str
    summary: str


@dataclass
class AgentResult:
    feedback: dict | None = None
    steps: list[AgentStep] = field(default_factory=list)
    fix_verified: bool | None = None
    stop: str = ""                       # "submitted" | "refusal" | "max_turns" | "no_submit" | "error"
    error: str | None = None
    usage: dict = field(default_factory=lambda: {"input_tokens": 0, "output_tokens": 0, "turns": 0})


def _short(text: str, n: int = 90) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1] + "…"


def search_lessons(query: str) -> list[dict]:
    out = []
    for score, _, e in search_kb(query, limit=3):
        if score >= 2:
            out.append({"id": e["module"], "topic": e["topic"],
                        "rule": e["learn"]["R"][:300], "common_mistake": e["learn"]["N"][:300]})
    return out


def verify_fix(fixed_code: str, stdin: str = "") -> tuple[bool, str]:
    """The corrected program must run without crashing and have no pylint *errors*."""
    run = run_code(fixed_code, stdin=stdin)
    errors = [f for f in analyze_code(fixed_code) if str(f.get("message-id", "")).startswith("E")]
    if not run["ran"]:
        return True, "not run (running code is switched off)"
    if not run["ok"]:
        return False, (f"The corrected program still fails: {run['error_type']}: "
                       f"{run['error_message']} (line {run['error_line']}).")
    if errors:
        return False, "pylint still reports: " + "; ".join(
            f"line {e['line']} {e['message-id']} {e['message']}" for e in errors)
    return True, "runs cleanly"


def execute_tool(name: str, args: dict, stdin: str = "") -> tuple[str, str]:
    """Run one tool. Returns (json_result_for_claude, one-line summary for the UI)."""
    if name == "run_code":
        r = run_code(args.get("code", ""), stdin=args.get("stdin") or stdin)
        if r["timed_out"]:
            note = "timed out"
        elif r["ok"]:
            note = f"ran OK, printed {_short(r['stdout'] or '(nothing)', 60)}"
        elif r["ran"]:
            note = f"crashed: {r['error_type']} on line {r['error_line']}"
        else:
            note = "running code is switched off"
        return json.dumps(r), note
    if name == "run_pylint":
        findings = [{"line": f.get("line"), "id": f.get("message-id"), "message": f.get("message")}
                    for f in analyze_code(args.get("code", ""))]
        note = (", ".join(f"line {f['line']} {f['id']}" for f in findings[:4]) or "no findings")
        return json.dumps(findings), f"pylint: {note}"
    if name == "search_lessons":
        hits = search_lessons(args.get("query", ""))
        note = ", ".join(f"{h['id']} {h['topic']}" for h in hits) or "no match"
        return json.dumps(hits), f"lessons for “{_short(args.get('query', ''), 40)}”: {note}"
    return json.dumps({"error": f"unknown tool {name}"}), f"unknown tool {name}"


def review(code: str, task: str, profile: dict, client, stdin: str = "",
           model: str = CLAUDE_MODEL) -> AgentResult:
    """Run the review agent on one piece of student code.

    ``task`` is what the code is supposed to do (the challenge text), so the agent
    can spot logic bugs. ``client`` is an ``anthropic.Anthropic`` instance, a
    ``GroqAgentClient`` (free), or a fake with the same ``beta.messages.create``
    method, in tests.
    """
    numbered = "\n".join(f"{i:>3} | {line}" for i, line in enumerate(code.splitlines(), 1))
    user = (f"Task the student was given:\n{task or 'Free practice: no specific task.'}\n\n"
            f"Student's code (line numbers added for reference):\n```\n{numbered}\n```\n"
            + (f"\nThe program reads this input:\n{stdin}\n" if stdin else ""))
    messages = [{"role": "user", "content": user}]
    result = AgentResult()
    fix_retries = 0
    nudged = False

    for _ in range(MAX_TURNS):
        try:
            response = client.beta.messages.create(
                model=model,
                max_tokens=16000,
                betas=[FALLBACK_BETA],
                fallbacks="default",
                output_config={"effort": AGENT_EFFORT},
                system=system_prompt(profile),
                tools=TOOLS,
                messages=messages,
            )
        except Exception as exc:  # noqa: BLE001 - the UI falls back to the plain pipeline
            result.stop, result.error = "error", str(exc)
            return result

        result.usage["turns"] += 1
        usage = getattr(response, "usage", None)
        if usage is not None:
            result.usage["input_tokens"] += getattr(usage, "input_tokens", 0) or 0
            result.usage["output_tokens"] += getattr(usage, "output_tokens", 0) or 0

        if response.stop_reason == "refusal":
            result.stop = "refusal"
            return result

        messages.append({"role": "assistant", "content": response.content})
        tool_uses = [b for b in response.content if b.type == "tool_use"]

        if not tool_uses:
            if response.stop_reason == "pause_turn":
                continue
            if nudged:
                result.stop = "no_submit"
                return result
            nudged = True
            messages.append({"role": "user",
                             "content": "Please call submit_feedback with your final feedback."})
            continue

        tool_results = []
        submitted = None
        for block in tool_uses:
            args = block.input if isinstance(block.input, dict) else json.loads(block.input)
            if block.name == "submit_feedback":
                ok, detail = verify_fix(args.get("fixed_code", ""), stdin)
                result.steps.append(AgentStep("verify_fix", f"checked the corrected code: {detail}"))
                if ok or fix_retries >= MAX_FIX_RETRIES:
                    submitted = args
                    result.fix_verified = ok
                    tool_results.append({"type": "tool_result", "tool_use_id": block.id,
                                         "content": "Feedback delivered to the student."})
                else:
                    fix_retries += 1
                    tool_results.append({"type": "tool_result", "tool_use_id": block.id,
                                         "is_error": True,
                                         "content": detail + " Repair fixed_code, test it with "
                                                    "run_code, then call submit_feedback again."})
            else:
                content, note = execute_tool(block.name, args, stdin)
                result.steps.append(AgentStep(block.name, note))
                tool_results.append({"type": "tool_result", "tool_use_id": block.id,
                                     "content": content})
        messages.append({"role": "user", "content": tool_results})

        if submitted is not None:
            result.feedback = submitted
            result.stop = "submitted"
            return result

    result.stop = "max_turns"
    return result


def feedback_markdown(fb: dict, fix_verified: bool | None) -> str:
    """Render the agent's structured feedback as C.O.D.E. markdown for the UI."""
    parts = [fb.get("summary", "")]
    issues = fb.get("issues") or []
    if not issues:
        parts.append("✅ **No problems found.** Your code does what the task asks.")
    for issue in issues:
        kind = {"crash": "💥 Crash", "logic": "🧠 Logic bug", "style": "🧹 Style"}.get(
            issue.get("kind"), "Issue")
        parts.append(
            f"---\n### 📍 Line {issue.get('line', '?')} — {issue.get('concept', '')}  ·  {kind}\n\n"
            f"**C — Cause**\n{issue.get('cause', '')}\n\n"
            f"**O — Output**\n{issue.get('output', '')}\n\n"
            f"**D — Demo**\n{issue.get('demo', '')}\n\n"
            f"**E — Edit**\n{issue.get('edit', '')}"
        )
    if issues and fb.get("fixed_code"):
        badge = ("✅ PyLearn ran this corrected version and it works." if fix_verified
                 else "⚠️ PyLearn could not confirm this corrected version runs cleanly.")
        parts.append(f"---\n#### Corrected program\n{badge}\n\n```python\n{fb['fixed_code'].rstrip()}\n```")
    if fb.get("next_step"):
        parts.append(f"**🚀 Try next:** {fb['next_step']}")
    return "\n\n".join(p for p in parts if p)
