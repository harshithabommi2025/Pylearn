"""Smoke tests that drive the real Streamlit UI with streamlit.testing.AppTest (no browser)."""
import importlib
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("PYLEARN_DATA_DIR", str(tmp_path))
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    import pylearn.llm
    import pylearn.storage
    importlib.reload(pylearn.storage)
    monkeypatch.setattr(pylearn.llm, "_ollama", lambda prompt: None)     # no local model in tests
    at = AppTest.from_file(APP, default_timeout=60)
    at.session_state["groq_api_key"] = ""
    return at


def test_signup_onboarding_and_lesson_feedback(app):
    app.run()
    assert not app.exception
    app.text_input[2].input("ana")                 # Create Account tab
    app.text_input[3].input("secret1")
    app.button[1].click().run()
    assert app.session_state["page"] == "onboarding"
    app.button[0].click().run()                    # Start Learning
    assert app.session_state["page"] == "home"
    assert not app.exception

    app.session_state["current_module"] = "M06"
    app.session_state["page"] = "lesson"
    app.run()
    analyse = next(b for b in app.button if "Analyse" in b.label)
    analyse.click().run()
    assert not app.exception
    text = " ".join(m.value for m in app.markdown)
    assert "C — Cause" in text


def test_ask_page_answers_from_knowledge_base(app):
    app.session_state["logged_in"] = True
    app.session_state["username"] = "ana"
    app.session_state["page"] = "ask"
    app.run()
    app.text_input(key="ask_q_page").input("What's the difference between print and return?")
    next(b for b in app.button if "Get answer" in b.label).click().run()
    assert not app.exception
    assert any("knowledge base" in m.value for m in app.markdown)


def test_deployed_groq_key_is_never_shown_in_the_page(app, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "gsk_server_only")
    app.run()
    app.text_input[2].input("bob")
    app.text_input[3].input("secret1")
    app.button[1].click().run()
    app.button[0].click().run()                    # Start Learning
    key_box = next(t for t in app.text_input if "Groq" in t.label)
    assert key_box.value == ""                     # the server's key is not sent to the browser
    assert any("review agent ready" in i.value for i in app.info)   # but the agent still uses it
