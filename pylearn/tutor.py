"""Question answering and "learn any topic" logic, independent of the UI.

Order of attack for a question:
1. a precise built-in answer (an "X vs Y" comparison or FAQ): instant and free;
2. an LLM answer to the exact question, grounded in the closest lesson;
3. the closest whole lesson, or a list of related lessons, if no LLM is available.
"""
from __future__ import annotations

from .curriculum import MODULE_MAP
from .llm import LLMSettings, complete
from .prompts import build_qa_prompt, build_topic_prompt, parse_lesson
from .retrieval import find_topic, is_confident, search_kb


def answer_question(question: str, profile: dict, settings: LLMSettings, module=None,
                    claude_client=None) -> dict:
    module_id = module["id"] if module else None
    hits = search_kb(question, module_id)
    confident = is_confident(hits, question)
    top = hits[0][2] if hits else None
    kind = top["kind"] if top else None

    refs = []
    for score, _, e in hits:
        if score >= 2 and e["module"] and e["module"] not in refs:
            refs.append(e["module"])

    result = {"question": question, "answer": "", "learn": None, "source": "related",
              "refs": refs[:3], "llm": None, "kind": kind, "errors": []}

    def from_builtin():
        result.update(answer=top["answer"], learn=top["learn"], source="kb")
        return result

    if confident and kind in ("compare", "faq"):
        return from_builtin()

    has_ai = settings.claude_enabled or bool(settings.groq_api_key.strip()) or claude_client
    if has_ai or not confident:
        context = [e for score, _, e in hits[:2] if score >= 3]
        llm = complete(build_qa_prompt(question, context, profile, module), settings,
                       claude_client=claude_client)
        result["errors"] = llm.errors
        if llm.text:
            if "NOT_PYTHON" in llm.text:
                result["source"] = "offtopic"
                return result
            learn, _ = parse_lesson(llm.text)
            result.update(answer=llm.text, learn=learn, source="ai", llm=llm.source)
            return result

    if confident:
        return from_builtin()
    return result


def resolve_topic(query: str, profile: dict, settings: LLMSettings, claude_client=None) -> dict:
    """Decide what to show for a topic: a built-in lesson, an AI lesson, or nothing."""
    known = find_topic(query)
    if known:
        return {"kind": "known", "id": known}
    llm = complete(build_topic_prompt(query, profile), settings, max_tokens=1200,
                   claude_client=claude_client)
    if not llm.text:
        return {"kind": "none", "query": query, "errors": llm.errors}
    if "NOT_PYTHON" in llm.text:
        return {"kind": "offtopic", "query": query}
    learn, code = parse_lesson(llm.text)
    return {"kind": "ai", "query": query, "title": query.strip().capitalize(),
            "learn": learn, "code": code, "raw": llm.text, "llm": llm.source}


def is_core_module(module_id: str) -> bool:
    return module_id in MODULE_MAP
