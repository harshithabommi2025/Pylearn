"""Prompt builders for the LLM features, and a parser for L.E.A.R.N. lessons.

Every prompt is personalised from the learner profile collected at onboarding:
experience level, topics already covered, and confidence reading error messages.
"""
from __future__ import annotations

import re

TONES = {
    "complete beginner": "Use very simple language, avoid jargon, use an everyday analogy.",
    "some experience": "Be clear and friendly. Basic Python terms are fine.",
    "intermediate": "Be concise. Standard Python terminology is fine.",
}


def tone_for(profile: dict) -> str:
    tone = TONES.get(profile.get("level", "beginner"), "Be clear and friendly.")
    if profile.get("confidence", 3) <= 2:
        tone += " The student finds error messages confusing, so explain them gently."
    return tone


def build_prompt(code, errors, profile, module_title):
    """Single-call C.O.D.E. feedback prompt (used by Groq / Ollama)."""
    level = profile.get("level", "beginner")
    topics = profile.get("topics", "basic Python")
    error_text = "\n".join(
        f"  Line {e['line']}: [{e.get('message-id', '')}] {e['message']}" for e in errors
    ) or "  None — the code looks clean!"

    return f"""You are a Python tutor teaching a {level} programmer about: {module_title}.
The student already knows: {topics}.
{tone_for(profile)}

Their code attempt:
```python
{code.strip()}
```

Analysis results:
{error_text}

Respond using the C.O.D.E. learning framework for EACH issue found:

**C — Cause**
What concept or mistake triggered this? (one simple sentence)

**O — Output**
What does Python actually produce — the exact error or wrong result?

**D — Demo**
A tiny broken snippet (2–4 lines) showing exactly where it goes wrong.

**E — Edit**
The corrected version with a note on what changed and WHY it works now.

If no issues found: C = what they understood correctly about {module_title},
O = what Python does with their clean code, D = highlight a line from their code
that shows good thinking, E = one concept to explore next in this topic area.
Be encouraging — learning takes practice. Never say "fix" when there is nothing broken.
"""


def build_qa_prompt(question, entries, profile, module=None):
    """Answer one student question in L.E.A.R.N. format, grounded in lesson material."""
    level = profile.get("level", "beginner")
    where = f"The student is currently on the lesson: {module['title']}.\n" if module else ""
    source = ""
    if entries:
        material = "\n\n".join(f"[{e['topic']}]\n{e['answer'][:900]}" for e in entries)
        source = f"Lesson material you can use:\n{material}\n\n"
    return (
        f"You are a friendly Python tutor for a {level} programmer. {tone_for(profile)}\n"
        f"{where}Student question: \"{question}\"\n\n{source}"
        "Answer THIS exact question using the L.E.A.R.N. framework. Use EXACTLY these headings, "
        "each on its own line, in this order, with nothing before the first heading:\n"
        "## L\n(Label: a direct answer to the question — 2 or 3 sentences)\n"
        "## E\n(Example: a short, correct Python code block in ```python fences, with comments)\n"
        "## A\n(Analogy: an everyday real-world comparison — 1 or 2 sentences)\n"
        "## R\n(Rule: the one most important rule to remember)\n"
        "## N\n(Note: the most common beginner mistake)\n"
        "Keep the whole answer under 220 words. "
        "If the question is not about Python or programming, reply with only: NOT_PYTHON"
    )


def build_topic_prompt(topic, profile):
    """Generate a full L.E.A.R.N. lesson (plus a practice snippet) on any topic."""
    level = profile.get("level", "beginner")
    return (
        f"You are a Python tutor. Teach the topic \"{topic}\" to a {level} programmer "
        f"using the L.E.A.R.N. framework. {tone_for(profile)}\n\n"
        "Use EXACTLY these section headings, each on its own line, in this order, "
        "with nothing before the first heading:\n"
        "## L\n(Label: what it is and why Python needs it — 2 or 3 sentences)\n"
        "## E\n(Example: a short, correct, runnable Python code block in ```python fences, with comments)\n"
        "## A\n(Analogy: an everyday real-world comparison — 2 or 3 sentences)\n"
        "## R\n(Rule: the single most important rule to remember)\n"
        "## N\n(Note: the most common beginner mistake, with a tiny wrong/right code snippet)\n"
        "## CODE\n(One short runnable practice snippet in a ```python block for the student to edit)\n\n"
        "If the topic is not about Python or programming, reply with only: NOT_PYTHON"
    )


def parse_lesson(text):
    """Split an AI lesson into ({L,E,A,R,N}, practice_code). (None, None) if malformed."""
    parts = re.split(r"(?m)^[ \t]*(?:#{1,4}|\*\*)[ \t]*(L|E|A|R|N|CODE)\b[^\n]*\n?", text)
    secs = {}
    for i in range(1, len(parts) - 1, 2):
        secs[parts[i]] = parts[i + 1].strip()
    if not all(secs.get(k) for k in "LEARN"):
        return None, None
    code = None
    m = re.search(r"```(?:python)?\n(.*?)```", secs.get("CODE", ""), re.S)
    if m:
        code = m.group(1).strip() + "\n"
    return {k: secs[k] for k in "LEARN"}, code
