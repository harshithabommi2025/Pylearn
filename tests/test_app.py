"""Smoke tests that drive the real Streamlit UI with streamlit.testing.AppTest (no browser)."""
import importlib
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("PYLEARN_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("PYLEARN_IGNORE_CLI_PROFILE", "1")
    for var in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_PROFILE", "GROQ_API_KEY"):
        monkeypatch.delenv(var, raising=False)
    import pylearn.llm
    import pylearn.storage
    importlib.reload(pylearn.storage)
    monkeypatch.setattr(pylearn.llm, "_ollama", lambda prompt: None)     # no local model in tests
    at = AppTest.from_file(APP, default_timeout=60)
    at.session_state["groq_api_key"] = ""
    at.session_state["anthropic_api_key"] = ""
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
