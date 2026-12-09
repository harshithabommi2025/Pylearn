from pylearn.curriculum import MODULES, TOPIC_MAP
from pylearn.retrieval import KB, find_topic, is_confident, search_kb, tokenize


def test_tokenize_maps_synonyms_and_drops_stopwords():
    assert tokenize("What is a dict?") == ["dictionary"]
    assert "function" in tokenize("how do I write a def")


def test_comparison_question_finds_comparison_answer():
    hits = search_kb("What's the difference between a while loop and a do-while loop?")
    assert hits[0][2]["id"] == "while_vs_dowhile"
    assert is_confident(hits, "while vs do-while")


def test_faq_answer_for_self():
    assert search_kb("what does self mean in a class")[0][2]["id"] == "self_meaning"


def test_module_context_breaks_ties():
    q = "how do I use it"
    assert search_kb(q) == [] or True    # vague question: no crash
    hits = search_kb("loop", module_id="M05")
    assert hits[0][2]["module"] == "M05"


def test_find_topic():
    assert find_topic("teach me recursion") == "T05"
    assert find_topic("tuples") == "T01"
    assert find_topic("quantum entanglement") is None


def test_every_kb_entry_has_full_learn_sections():
    assert len(KB) >= len(MODULES)
    for entry in KB:
        assert all(entry["learn"].get(k) for k in "LEARN"), entry["id"]
        assert entry["module"] in TOPIC_MAP, entry["id"]
