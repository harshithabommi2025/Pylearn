"""Keyword retrieval over the lessons and FAQ: powers "Ask PyLearn" and "Learn Any Topic".

A question is tokenized (stopwords removed, light stemming, synonyms mapped),
then scored against every knowledge-base entry. Matches on an entry's
keywords count most, then its question, then its body text. No embeddings or
network calls, so it is instant, free and deterministic (easy to test).
"""
import re

from .curriculum import EXTRA_TOPICS, MODULE_KEYWORDS, MODULES
from .faq import EXTRA_QA

STOPWORDS = set("""a an the is are was were be been am do does did to of in on at by
and or but it its this that these those i you we they my your our me can could should
would will how what whats why when where which who please explain tell about understand
help get got use using used like make want know mean means has have had not no yes also
just really very much some any there their them then than so as python
 don doesn didn isn aren wasn won couldn shouldn wouldn""".split())

COMPARE_WORDS = {"difference", "differences", "different", "differ", "differs",
                 "versus", "vs", "between", "compare", "comparison", "contrast"}

SYNONYMS = {
    "def": "function", "func": "function", "fn": "function",
    "dict": "dictionary", "oop": "class", "object": "class",
    "iterate": "loop", "iteration": "loop", "iterating": "loop",
    "exception": "error", "bug": "error", "crash": "error", "traceback": "error",
    "str": "string", "int": "integer", "bool": "boolean",
    "if": "conditional", "elif": "conditional", "else": "conditional",
    "var": "variable", "array": "list", "arr": "list", "kwarg": "arg",
}

def _norm(text):
    t = text.lower()
    t = re.sub(r"do[\s\-]*while", " dowhile ", t)
    t = re.sub(r"[!<>]=", " cmpop ", t)
    t = t.replace("==", " equalcompare ")
    t = t.replace("=", " assignop ")
    return t

def _stem(w):
    if w.endswith("sses"):
        return w[:-2]
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w

def tokenize(text):
    out = []
    for w in re.findall(r"[a-z0-9_]+", _norm(text)):
        if w in STOPWORDS or w in COMPARE_WORDS or len(w) < 2:
            continue
        w = _stem(w)
        out.append(SYNONYMS.get(w, w))
    return out



TOPIC_FILLER = {"learn", "teach", "topic", "lesson", "tutorial", "basic",
                "introduction", "intro", "course", "study", "show"}


def learn_text(learn):
    """Join a L.E.A.R.N. dict into one markdown string."""
    return "\n\n".join(learn[k] for k in "LEARN")


def _index(entry):
    entry["answer"] = learn_text(entry["learn"])
    entry["_topic"] = set(tokenize(entry["topic"]))
    entry["_kw"] = set(tokenize(entry["topic"] + " " + entry["kw"]))
    entry["_q"] = set(tokenize(entry["question"]))
    entry["_body"] = set(tokenize(entry["answer"]))
    return entry


def build_kb(modules=MODULES, topics=EXTRA_TOPICS, faq=EXTRA_QA):
    """Index every lesson, extra topic and FAQ answer for keyword search."""
    kb = []
    for m in modules:
        kb.append(_index(dict(
            id=m["id"], topic=m["title"], module=m["id"], kind="concept",
            question=f"What is {m['title']}? {m['tagline']}",
            kw=MODULE_KEYWORDS.get(m["id"], ""), learn=m["learn"])))
    for t in topics:
        kb.append(_index(dict(
            id=t["id"], topic=t["title"], module=t["id"], kind="concept",
            question=f"What is {t['title']}? {t['tagline']}", kw=t["kw"], learn=t["learn"])))
    for x in faq:
        kb.append(_index(dict(
            id=x["id"], topic=x["topic"], module=x["module"], kind=x["kind"],
            question=x["q"], kw=x["kw"], learn=x["learn"])))
    return kb


KB = build_kb()


def _score(entry, tokens):
    score, hits = 0.0, 0
    for t in tokens:
        if t in entry["_kw"]:
            score += 3
            hits += 1
        elif t in entry["_q"]:
            score += 2
            hits += 1
        elif t in entry["_body"]:
            score += 1
    return score, hits


def search_kb(query, module_id=None, limit=3, kb=None):
    """Return [(score, coverage, entry), ...], best first.

    coverage = share of the query's words that matched a keyword or question.
    """
    kb = KB if kb is None else kb
    is_compare = bool(set(re.findall(r"[a-z]+", query.lower())) & COMPARE_WORDS)
    qt = list(dict.fromkeys(tokenize(query)))
    if not qt:
        return []
    scored = []
    for e in kb:
        score, hits = _score(e, qt)
        if score == 0:
            continue
        score += sum(1 for t in qt if t in e["_topic"])   # prefer the entry whose title matches
        if e["kind"] == "compare":
            score = score + 1.5 * hits if is_compare else score * 0.8
        if module_id and e["module"] == module_id:
            score += 1.5
        scored.append((score, hits / len(qt), e))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:limit]


def is_confident(hits, question):
    """True when the top hit is strong enough to answer without an LLM."""
    if not hits:
        return False
    need = 3 if len(set(tokenize(question))) <= 1 else 6
    return hits[0][0] >= need and hits[0][1] >= 0.5


def find_topic(query, kb=None):
    """Return the id of the lesson that best matches a topic name, or None."""
    kb = KB if kb is None else kb
    qt = [t for t in dict.fromkeys(tokenize(query)) if t not in TOPIC_FILLER]
    if not qt:
        return None
    need = 3 if len(qt) == 1 else 6
    best = None
    for e in kb:
        if e["kind"] != "concept":
            continue
        score, hits = _score(e, qt)
        score += sum(1 for t in qt if t in e["_topic"])
        if score >= need and hits / len(qt) >= 0.5 and (best is None or score > best[0]):
            best = (score, e["id"])
    return best[1] if best else None
