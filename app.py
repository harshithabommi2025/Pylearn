"""
PyLearn — an AI tutor that helps beginners understand Python code.
RCSA Graduate Project — Harshitha Bommi · University of Central Oklahoma

Run:   streamlit run app.py
Setup: pip install -r requirements.txt

This file is the Streamlit UI only. The logic lives in the ``pylearn`` package:
curriculum and FAQ data, retrieval, prompts, LLM providers, the Claude review
agent, code analysis and storage.
"""
from __future__ import annotations

import os
from pathlib import Path

import streamlit as st

from pylearn import storage
from pylearn.agent import feedback_markdown, review
from pylearn.analysis import PylintMissing, analyze_code, run_code
from pylearn.curriculum import EXTRA_TOPICS, MODULE_MAP, MODULES, TOPIC_MAP, TOTAL_MODULES
from pylearn.explanations import code_feedback, friendly
from pylearn.llm import SOURCE_LABELS, LLMSettings, complete, make_agent_client
from pylearn.prompts import build_prompt
from pylearn.retrieval import search_kb
from pylearn.tutor import answer_question, resolve_topic

SECTIONS = [
    ("🌱 Foundations", MODULES[0:5]),
    ("🔧 Core Building Blocks", MODULES[5:9]),
    ("📚 Advanced Topics", MODULES[9:12]),
    ("🎯 Precision & Safety", MODULES[12:15]),
]

# ─────────────────────────────────────────────────────────────────────────────
#  Page setup and session
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(page_title="PyLearn", page_icon="🐍", layout="wide")
st.markdown("""
<style>
[data-testid="stSidebar"] { background: #0f172a; }
[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
[data-testid="stSidebar"] .stButton>button { background: #1e293b; border-color: #334155; }
[data-testid="stSidebar"] .stButton>button:hover { background: #334155; }
[data-testid="stSidebar"] [data-baseweb="notification"], [data-testid="stSidebar"] [data-testid="stAlertContainer"] { background: #1e293b !important; }
[data-testid="stSidebar"] input { background: #1e293b; }
.stButton>button { border-radius: 8px; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

for k, v in [("logged_in", False), ("username", ""), ("page", "login"), ("profile", {}),
             ("current_module", None), ("llm_source", None)]:
    st.session_state.setdefault(k, v)


def _secret(name: str) -> str:
    """Read a key from Streamlit secrets, the environment, or .streamlit/<name> (local file)."""
    try:
        return str(st.secrets[name]).strip()
    except Exception:  # noqa: BLE001 - no secrets file is normal when running locally
        pass
    if os.environ.get(name):
        return os.environ[name].strip()
    for fname in (name.lower(), "groq_key" if name == "GROQ_API_KEY" else ""):
        path = Path(__file__).parent / ".streamlit" / fname
        if fname and path.exists():
            return path.read_text().split("=", 1)[-1].strip().strip('"').strip("'")
    return ""


st.session_state.setdefault("anthropic_api_key", _secret("ANTHROPIC_API_KEY"))
st.session_state.setdefault("groq_api_key", _secret("GROQ_API_KEY"))


def settings() -> LLMSettings:
    return LLMSettings(anthropic_api_key=st.session_state.get("anthropic_api_key", ""),
                       groq_api_key=st.session_state.get("groq_api_key", ""))


def go(page: str):
    st.session_state.page = page
    st.rerun()


def show_errors(errors):
    for err in errors or []:
        st.error(err)


# ─────────────────────────────────────────────────────────────────────────────
#  Shared UI pieces
# ─────────────────────────────────────────────────────────────────────────────
def render_learn(learn):
    """Display a L.E.A.R.N. concept card with styled sections."""
    st.markdown("""
<div style="background:#0f172a;color:#e2e8f0;border-radius:10px;
            padding:14px 20px 6px 20px;margin-bottom:16px;font-size:0.95em;">
  <strong style="letter-spacing:3px;font-size:1.05em;">L.E.A.R.N.</strong>
  &nbsp;·&nbsp; <span style="opacity:0.75;">Label · Example · Analogy · Rule · Note</span>
</div>
""", unsafe_allow_html=True)
    icons = {"L": ("🏷️", "Label", "#1e3a5f", "#bfdbfe"),
             "E": ("💻", "Example", "#1e4038", "#a7f3d0"),
             "A": ("🔗", "Analogy", "#3b1f5e", "#ddd6fe"),
             "R": ("📌", "Rule", "#4a2512", "#fed7aa"),
             "N": ("⚠️", "Note", "#3b1e1e", "#fecaca")}
    for key in "LEARN":
        icon, label, bg, border = icons[key]
        st.markdown(
            f'<div style="background:{bg};border-left:4px solid {border};'
            f'border-radius:8px;padding:12px 16px;margin-bottom:10px;">'
            f'<strong style="color:{border};font-size:1.1em;">{icon} {key} — {label}</strong></div>',
            unsafe_allow_html=True)
        st.markdown(learn.get(key, ""))
        st.markdown("")


def go_to_topic(mid):
    """Open a lesson: core modules open the lesson page, extras open the topic page."""
    if mid in MODULE_MAP:
        st.session_state.current_module = mid
        go("lesson")
    st.session_state["topic_view"] = {"kind": "known", "id": mid}
    go("topics")


NO_AI_HINT = ("Add a **free Groq key** in **AI Settings** in the sidebar "
              "for direct answers to any question.")


def render_answer(res, key):
    st.markdown("---")
    st.caption(f"You asked: “{res['question']}”")
    show_errors(res.get("errors"))
    src = res["source"]
    if src == "kb" and res.get("kind") == "concept":
        st.markdown("#### 📖 The lesson that covers your question")
        st.info("PyLearn doesn't have a one-line answer for this yet, so here is the lesson "
                "that explains it. " + NO_AI_HINT)
    elif src == "kb":
        st.markdown("#### 📚 Answer from the PyLearn knowledge base")
    elif src == "ai":
        st.markdown(f"#### 🤖 AI answer ({SOURCE_LABELS.get(res.get('llm'), 'AI')})")
    elif src == "offtopic":
        st.warning("That doesn't look like a Python question. Try asking about a Python concept, "
                   "for example *“What is a list?”*")
    else:
        st.markdown("#### 🔍 I couldn't find an exact answer")
        st.info("That question isn't in the lessons yet. " + NO_AI_HINT
                + (" Meanwhile, these lessons are the closest match:" if res["refs"] else ""))
    if src in ("kb", "ai"):
        if res.get("learn"):
            render_learn(res["learn"])
        else:
            st.markdown(res["answer"])
    if res["refs"]:
        st.markdown("**📖 Related lessons**")
        cols = st.columns(len(res["refs"]))
        for col, mid in zip(cols, res["refs"]):
            m = TOPIC_MAP[mid]
            if col.button(f"{m['icon']} {m['title']}", key=f"rel_{key}_{mid}", use_container_width=True):
                go_to_topic(mid)
    if src == "ai" and st.button("📘 Teach me this as a full lesson", key=f"teach_{key}",
                                 use_container_width=True):
        st.session_state["topic_pending"] = res["question"]
        go("topics")


def ask(question, module=None):
    res = answer_question(question, st.session_state.profile, settings(), module)
    st.session_state.llm_source = res.get("llm") or st.session_state.llm_source
    return res


def ask_box(key, module=None, placeholder="e.g. What's the difference between a function and a class?"):
    """A question box that fetches the answer (press Enter or click)."""
    with st.form(f"ask_form_{key}"):
        q = st.text_input("Ask any Python question", placeholder=placeholder, key=f"ask_q_{key}")
        sub = st.form_submit_button("🔎 Get answer", use_container_width=True)
    if sub:
        if q.strip():
            with st.spinner("Looking that up…"):
                st.session_state[f"ask_res_{key}"] = ask(q.strip(), module)
        else:
            st.warning("Please type a question first.")
    res = st.session_state.get(f"ask_res_{key}")
    if res:
        render_answer(res, key)


def _ask_example(key, question):
    st.session_state[f"ask_res_{key}"] = ask(question)


def render_module_list(progress, prefix):
    for section_title, section_modules in SECTIONS:
        st.markdown(f"### {section_title}")
        for mod in section_modules:
            completed = mod["id"] in progress
            understood = progress.get(mod["id"], {}).get("understood")
            badge = "✅" if (completed and understood) else ("🔁" if completed else "⬜")
            col1, col2 = st.columns([5, 1])
            with col1:
                st.markdown(f"**{badge} {mod['icon']} {mod['title']}**")
                st.caption(mod["tagline"])
                if completed:
                    label = "Understood ✓" if understood else "Needs more practice"
                    st.caption(f"Status: {label} · {progress[mod['id']]['completed_at'][:10]}")
            with col2:
                if st.button("Review" if completed else "Start", key=f"{prefix}_{mod['id']}",
                             use_container_width=True):
                    st.session_state.current_module = mod["id"]
                    go("lesson")
            st.markdown("---")


def render_code_review(code, task, module_title, module_id=""):
    """Analyse code and show C.O.D.E. feedback.

    With Claude or a free Groq key, the review agent investigates (runs, lints,
    looks up lessons, verifies its fix). Otherwise: pylint + one LLM call, or
    the built-in rule-based explanations.
    """
    profile = st.session_state.profile
    client, backend = make_agent_client(settings())
    if client is not None:
        with st.spinner(f"The review agent ({backend}) is running and checking your code…"):
            result = review(code, task, profile, client)
        if result.feedback:
            st.session_state.llm_source = "claude" if backend == "Claude" else "groq"
            st.markdown(f"### 🤖 C.O.D.E. Feedback · review agent on {backend}")
            st.caption("**C**ause · **O**utput · **D**emo · **E**dit")
            st.markdown(feedback_markdown(result.feedback, result.fix_verified))
            with st.expander(f"🔎 How the agent checked your code ({len(result.steps)} steps)"):
                for i, step in enumerate(result.steps, 1):
                    st.markdown(f"{i}. `{step.tool}` — {step.summary}")
                st.caption(f"{result.usage['turns']} model turns · "
                           f"{result.usage['input_tokens']:,} input / "
                           f"{result.usage['output_tokens']:,} output tokens")
            lesson = result.feedback.get("related_lesson_id")
            if lesson in TOPIC_MAP:
                t = TOPIC_MAP[lesson]
                if st.button(f"📖 Review the lesson: {t['icon']} {t['title']}", key=f"agent_lesson_{lesson}"):
                    go_to_topic(lesson)
            return
        st.warning(f"The review agent couldn't finish ({result.stop}"
                   + (f": {result.error}" if result.error else "") + "), so here is the standard feedback.")

    with st.spinner("Analysing…"):
        try:
            errors = analyze_code(code)
        except PylintMissing as exc:
            st.error(str(exc))
            errors = []
        run = run_code(code)
    if errors:
        st.warning(f"**{len(errors)} learning moment(s) found:**")
        for e in errors:
            st.markdown(f"- Line {e['line']} — **{friendly(e.get('message-id', ''))}**")
    else:
        st.success("✅ pylint found no problems.")
    if run["ran"]:
        with st.expander("▶️ What happened when PyLearn ran your code", expanded=not run["ok"]):
            if run["stdout"]:
                st.code(run["stdout"], language="text")
            if not run["ok"]:
                st.error(f"{run['error_type']}: {run['error_message']}"
                         + (f" (line {run['error_line']})" if run["error_line"] else ""))

    st.markdown("---")
    st.markdown("### 🤖 C.O.D.E. Feedback")
    st.caption("**C**ause · **O**utput · **D**emo · **E**dit")
    with st.spinner("Generating learning feedback…"):
        llm = complete(build_prompt(code, errors, profile, module_title), settings())
    show_errors(llm.errors)
    if llm.text:
        st.session_state.llm_source = llm.source
        st.markdown(llm.text)
    else:
        st.info("💡 *Using built-in C.O.D.E. explanations. " + NO_AI_HINT + "*")
        st.markdown(code_feedback(errors, profile, module_id))


# ─────────────────────────────────────────────────────────────────────────────
#  Sidebar
# ─────────────────────────────────────────────────────────────────────────────
if st.session_state.logged_in:
    progress = storage.get_user_progress(st.session_state.username)
    with st.sidebar:
        st.markdown(f"## 👤 {st.session_state.username}")
        st.progress(len(progress) / TOTAL_MODULES, text=f"{len(progress)}/{TOTAL_MODULES} modules completed")
        if st.session_state.profile:
            st.caption(f"🎓 {st.session_state.profile.get('level', '').title()}")
        st.divider()
        for label, page in [("🏠 Home", "home"), ("💬 Ask PyLearn", "ask"),
                            ("🎯 Learn Any Topic", "topics"), ("📚 Learning Dashboard", "dashboard"),
                            ("✏️ Free Practice", "practice"), ("📊 My Progress", "progress_page"),
                            ("ℹ️ About PyLearn", "about")]:
            if st.button(label, key=f"nav_{page}", use_container_width=True):
                go(page)
        if st.button("🚪 Logout", use_container_width=True):
            for k in list(st.session_state.keys()):
                if k not in ("anthropic_api_key", "groq_api_key"):
                    del st.session_state[k]
            st.rerun()
        st.divider()
        with st.expander("🤖 AI Settings", expanded=False):
            st.markdown("Everything works without a key. A **free Groq key** turns on AI answers "
                        "and the review agent. A local **Ollama** model adds AI answers.")
            g_key = st.text_input("Groq API key (free)", value=st.session_state.groq_api_key,
                                  type="password", placeholder="gsk_...",
                                  help="Free at console.groq.com → API Keys")
            st.markdown("**Optional, paid:** an Anthropic key runs the review agent on Claude "
                        "instead of Groq. Leave it blank to skip.")
            a_key = st.text_input("Anthropic API key (optional, paid)",
                                  value=st.session_state.anthropic_api_key,
                                  type="password", placeholder="sk-ant-...",
                                  help="Billed per use at console.anthropic.com. Kept in this browser session only.")
            if (a_key, g_key) != (st.session_state.anthropic_api_key, st.session_state.groq_api_key):
                st.session_state.anthropic_api_key, st.session_state.groq_api_key = a_key, g_key
                st.session_state.llm_source = None
                st.rerun()
            st.caption("Or run Ollama locally: `ollama run phi3:mini`")
        s = settings()
        if s.claude_enabled:
            st.success("🟢 Claude review agent ready")
        elif st.session_state.llm_source in ("groq", "ollama"):
            st.success(f"🟢 {SOURCE_LABELS[st.session_state.llm_source]} connected")
        elif s.groq_api_key:
            st.info("🔑 Groq key saved — review agent ready (free)")
        else:
            st.warning("🔴 No AI — using built-in C.O.D.E.")

page = st.session_state.page

# ─────────────────────────────────────────────────────────────────────────────
#  Login / register
# ─────────────────────────────────────────────────────────────────────────────
if not st.session_state.logged_in:
    st.markdown("## 🐍 PyLearn")
    st.markdown("**Learn Python by doing: 15 guided modules, real code analysis, and an AI tutor "
                "that explains every mistake in the C.O.D.E. format.**")
    st.markdown("---")
    t1, t2 = st.tabs(["🔑 Login", "✨ Create Account"])
    with t1, st.form("lf"):
        u = st.text_input("Username")
        pw = st.text_input("Password", type="password")
        if st.form_submit_button("Login →", use_container_width=True):
            user = storage.authenticate(u, pw)
            if user:
                st.session_state.update(logged_in=True, username=u, profile=user.get("profile", {}))
                go("home" if user.get("profile") else "onboarding")
            else:
                st.error("Incorrect username or password.")
    with t2, st.form("rf"):
        nu = st.text_input("Choose a username")
        npw = st.text_input("Password (min 6 chars)", type="password")
        if st.form_submit_button("Create Account →", use_container_width=True):
            err = storage.create_user(nu, npw)
            if err:
                st.error(err)
            else:
                st.session_state.update(logged_in=True, username=nu, profile={})
                go("onboarding")

# ─────────────────────────────────────────────────────────────────────────────
#  Onboarding
# ─────────────────────────────────────────────────────────────────────────────
elif page == "onboarding":
    st.markdown("## 👋 Welcome to PyLearn!")
    st.markdown("Answer 3 quick questions so PyLearn can personalise every explanation for you.")
    st.markdown("---")
    with st.form("of"):
        lr = st.radio("**Q1 — Your Python experience:**",
                      ["Complete beginner (< 1 month)", "Some experience (1–6 months)",
                       "Intermediate (6 months+)"])
        topics = st.multiselect(
            "**Q2 — Topics you've already covered:**",
            ["Variables & Data Types", "Strings", "Conditionals (if/else)", "for Loops", "while Loops",
             "Functions", "Lists", "Dictionaries", "Error Handling", "File I/O", "Classes & OOP",
             "Modules & Imports"],
            default=["Variables & Data Types"])
        conf = st.slider("**Q3 — How comfortable are you reading Python error messages?**", 1, 5, 2,
                         help="1 = very confused  ·  5 = totally comfortable")
        if st.form_submit_button("Start Learning →", use_container_width=True):
            lmap = {"Complete beginner (< 1 month)": "complete beginner",
                    "Some experience (1–6 months)": "some experience",
                    "Intermediate (6 months+)": "intermediate"}
            profile = {"level": lmap[lr], "topics": ", ".join(topics) or "basic Python", "confidence": conf}
            storage.save_profile(st.session_state.username, profile)
            st.session_state.profile = profile
            go("home")

# ─────────────────────────────────────────────────────────────────────────────
#  Home (ask-first)
# ─────────────────────────────────────────────────────────────────────────────
elif page in ("home", "login"):
    progress = storage.get_user_progress(st.session_state.username)
    st.markdown(f"## 👋 Hi {st.session_state.username}! What do you want to learn today?")
    st.markdown("Ask any Python question and PyLearn **finds the answer for you**.")
    ask_box("home")
    st.caption("Not sure what to ask? Try one of these:")
    examples = ["What's the difference between while and do-while loops?", "Why do I get a NameError?",
                "What's the difference between a list and a dictionary?", "What is recursion?"]
    cols = st.columns(2)
    for i, ex in enumerate(examples):
        cols[i % 2].button(ex, key=f"home_ex_{i}", use_container_width=True,
                           on_click=_ask_example, args=("home", ex))
    st.markdown("---")
    c1, c2 = st.columns(2)
    if c1.button("🎯 Learn any topic", key="home_topics", use_container_width=True):
        go("topics")
    if c2.button("✏️ Free practice", key="home_practice", use_container_width=True):
        go("practice")
    with st.expander(f"📚 Learning Dashboard — {len(progress)}/{TOTAL_MODULES} modules completed",
                     expanded=False):
        render_module_list(progress, "homemod")

# ─────────────────────────────────────────────────────────────────────────────
#  Ask PyLearn
# ─────────────────────────────────────────────────────────────────────────────
elif page == "ask":
    st.markdown("## 💬 Ask PyLearn")
    st.markdown("Ask any Python question and PyLearn **finds the answer for you**.")
    st.caption("It checks the lesson knowledge base first (instant), then asks the AI if needed.")
    st.markdown("**Try one of these:**")
    examples = ["What's the difference between a function and a class?",
                "What's the difference between while and do-while loops?",
                "Why do I get a NameError?", "What's the difference between a list and a dictionary?"]
    cols = st.columns(2)
    for i, ex in enumerate(examples):
        cols[i % 2].button(ex, key=f"ask_ex_{i}", use_container_width=True,
                           on_click=_ask_example, args=("page", ex))
    ask_box("page")

# ─────────────────────────────────────────────────────────────────────────────
#  Learn Any Topic
# ─────────────────────────────────────────────────────────────────────────────
elif page == "topics":
    st.markdown("## 🎯 Learn Any Topic")
    st.markdown("Choose **any** Python topic, in any order. PyLearn builds the lesson for you.")
    pending = st.session_state.pop("topic_pending", None)
    if pending:
        with st.spinner(f"Preparing a lesson on “{pending}”…"):
            st.session_state["topic_view"] = resolve_topic(pending, st.session_state.profile, settings())
    with st.form("topic_form"):
        tq = st.text_input("What do you want to learn?", key="topic_q",
                           placeholder="e.g. recursion, tuples, lambda, list comprehensions…")
        go_btn = st.form_submit_button("📘 Teach me", use_container_width=True)
    if go_btn:
        if tq.strip():
            with st.spinner(f"Preparing a lesson on “{tq.strip()}”…"):
                st.session_state["topic_view"] = resolve_topic(tq.strip(), st.session_state.profile, settings())
        else:
            st.warning("Please type a topic first.")

    st.markdown("**✨ Popular topics beyond the core 15**")
    cols = st.columns(3)
    for i, t in enumerate(EXTRA_TOPICS):
        if cols[i % 3].button(f"{t['icon']} {t['title']}", key=f"pop_{t['id']}", use_container_width=True):
            st.session_state["topic_view"] = {"kind": "known", "id": t["id"]}
    with st.expander("📚 Core curriculum — 15 lessons, open any one in any order"):
        cols = st.columns(3)
        for i, m in enumerate(MODULES):
            if cols[i % 3].button(f"{m['icon']} {m['title']}", key=f"core_{m['id']}", use_container_width=True):
                st.session_state["topic_view"] = {"kind": "known", "id": m["id"]}

    view = st.session_state.get("topic_view")
    if view:
        st.markdown("---")
        kind = view["kind"]
        show_errors(view.get("errors"))
        practice_code = None
        if kind == "known":
            obj = TOPIC_MAP[view["id"]]
            st.markdown(f"## {obj['icon']} {obj['title']}")
            st.markdown(f"*{obj['tagline']}*")
            render_learn(obj["learn"])
            if view["id"] in MODULE_MAP:
                st.info("This topic is part of the core curriculum, so it has a coding challenge.")
                if st.button("💻 Open the full lesson & challenge →", key="topic_open_full",
                             use_container_width=True):
                    go_to_topic(view["id"])
            else:
                practice_code = obj.get("code")
        elif kind == "ai":
            st.markdown(f"## 🎓 {view['title']}")
            st.caption(f"🤖 Lesson generated by {SOURCE_LABELS.get(view.get('llm'), 'AI')} "
                       "in the L.E.A.R.N. format")
            if view.get("learn"):
                render_learn(view["learn"])
                practice_code = view.get("code")
            else:
                st.markdown(view["raw"])
        elif kind == "offtopic":
            st.warning(f"“{view['query']}” doesn't look like a Python topic. "
                       "Try something like *recursion*, *tuples* or *file handling*.")
        else:
            st.markdown(f"## 🔍 No lesson for “{view['query']}” yet")
            st.info("That topic isn't built in. " + NO_AI_HINT + " These lessons are the closest match:")
            shown = []
            for score, _, e in search_kb(view["query"], None, limit=6):
                if e["kind"] == "concept" and score >= 2 and e["id"] not in shown:
                    shown.append(e["id"])
            for mid in shown[:3]:
                t = TOPIC_MAP[mid]
                if st.button(f"{t['icon']} {t['title']}", key=f"near_{mid}", use_container_width=True):
                    go_to_topic(mid)
        if practice_code:
            st.markdown("### 💻 Try it yourself")
            st.code(practice_code, language="python")
            if st.button("✏️ Open in Free Practice", key="topic_practice", use_container_width=True):
                st.session_state["practice_code"] = practice_code
                go("practice")
        st.markdown("---")
        st.markdown("**Questions about this topic?**")
        ask_box("topic")

# ─────────────────────────────────────────────────────────────────────────────
#  Learning dashboard
# ─────────────────────────────────────────────────────────────────────────────
elif page == "dashboard":
    progress = storage.get_user_progress(st.session_state.username)
    st.markdown("## 🐍 PyLearn — Learning Dashboard")
    st.markdown("Each module has a concept lesson and a real coding challenge with C.O.D.E. feedback.")
    st.progress(len(progress) / TOTAL_MODULES, text=f"**{len(progress)} of {TOTAL_MODULES} modules completed**")
    st.markdown("---")
    render_module_list(progress, "mod")

# ─────────────────────────────────────────────────────────────────────────────
#  Lesson page
# ─────────────────────────────────────────────────────────────────────────────
elif page == "lesson":
    mod = MODULE_MAP.get(st.session_state.current_module)
    if not mod:
        go("dashboard")
    progress = storage.get_user_progress(st.session_state.username)
    if st.button("← Back to Dashboard"):
        go("dashboard")
    st.markdown(f"## {mod['icon']} {mod['title']}")
    st.markdown(f"*{mod['tagline']}*")
    st.markdown("---")
    tab_learn, tab_challenge = st.tabs(["📖 Learn the Concept", "💻 Try the Challenge"])

    with tab_learn:
        render_learn(mod["learn"])
        st.markdown("---")
        st.markdown("### 🙋 Still have questions?")
        ask_box(f"lesson_{mod['id']}", module=mod,
                placeholder=f"e.g. How does {mod['title'].split()[0].lower()} work with loops?")

    with tab_challenge:
        st.markdown(f"**{mod['challenge_intro']}**")
        st.markdown("Edit the code, then click **Analyse** to get C.O.D.E. feedback:")
        code = st.text_area("Code:", value=mod["challenge_code"], height=220, key=f"code_{mod['id']}")
        if st.button("🔍 Analyse with C.O.D.E.", type="primary", use_container_width=True) and code.strip():
            st.markdown("---")
            render_code_review(code, f"{mod['title']}: {mod['challenge_intro']}", mod["title"], mod["id"])

        st.markdown("---")
        st.markdown("**How did this go for you?**")
        c1, c2 = st.columns(2)
        if c1.button("✅ I understood this!", use_container_width=True, key=f"understood_{mod['id']}"):
            storage.mark_module(st.session_state.username, mod["id"], True)
            st.rerun()
        if c2.button("🔁 I need more practice", use_container_width=True, key=f"practice_{mod['id']}"):
            storage.mark_module(st.session_state.username, mod["id"], False)
            st.rerun()
        if mod["id"] in progress:
            rec = progress[mod["id"]]
            label = "✅ Understood" if rec["understood"] else "🔁 Needs more practice"
            st.info(f"You previously marked this: **{label}** on {rec['completed_at'][:10]}")
        idx = next(i for i, m in enumerate(MODULES) if m["id"] == mod["id"])
        if idx < len(MODULES) - 1:
            nxt = MODULES[idx + 1]
            if st.button(f"Next: {nxt['icon']} {nxt['title']} →", use_container_width=True):
                st.session_state.current_module = nxt["id"]
                go("lesson")

# ─────────────────────────────────────────────────────────────────────────────
#  Free practice
# ─────────────────────────────────────────────────────────────────────────────
elif page == "practice":
    st.markdown("## ✏️ Free Practice")
    st.markdown("Paste any Python code, including code an AI assistant wrote for you, and get "
                "C.O.D.E. feedback that explains what it really does.")
    st.markdown("---")
    code = st.text_area("Your Python code:", height=280, value=st.session_state.pop("practice_code", ""),
                        placeholder="# Paste your Python code here…")
    task = st.text_input("What is this code supposed to do? (optional, helps catch logic bugs)",
                         placeholder="e.g. print the average of a list of scores")
    if st.button("🔍 Analyse", type="primary", use_container_width=True):
        if code.strip():
            render_code_review(code, task, "General Python")
        else:
            st.warning("Please enter some code first.")

# ─────────────────────────────────────────────────────────────────────────────
#  Progress
# ─────────────────────────────────────────────────────────────────────────────
elif page == "progress_page":
    st.markdown("## 📊 My Learning Progress")
    progress = storage.get_user_progress(st.session_state.username)
    profile = st.session_state.profile
    done = len(progress)
    understood = sum(1 for v in progress.values() if v.get("understood"))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Modules Completed", f"{done}/{TOTAL_MODULES}")
    c2.metric("Understood ✅", understood)
    c3.metric("Need More Practice 🔁", done - understood)
    c4.metric("Remaining ⬜", TOTAL_MODULES - done)
    st.markdown("---")
    for section_title, section_mods in SECTIONS:
        st.markdown(f"### {section_title}")
        for mod in section_mods:
            rec = progress.get(mod["id"])
            if rec:
                label = "✅ Understood" if rec["understood"] else "🔁 Needs more practice"
                st.markdown(f"**{mod['icon']} {mod['title']}** — {label} *(completed {rec['completed_at'][:10]})*")
            else:
                st.markdown(f"**{mod['icon']} {mod['title']}** — ⬜ Not started yet")
    st.markdown("---")
    if profile:
        st.markdown(f"**Your level:** {profile.get('level', '').title()}")
        st.markdown(f"**Topics covered:** {profile.get('topics', '—')}")
        st.markdown(f"**Confidence with errors:** {profile.get('confidence', '?')}/5")
    if st.button("✏️ Update my profile"):
        go("onboarding")

# ─────────────────────────────────────────────────────────────────────────────
#  About
# ─────────────────────────────────────────────────────────────────────────────
elif page == "about":
    st.markdown("## ℹ️ About PyLearn")
    st.markdown("""
**PyLearn — LLM-Based Intelligent Code Review System for Beginner Python Learners**

*RCSA Graduate Research Project · University of Central Oklahoma*
*Researcher: Harshitha Bommi*
""")
    st.markdown("---")
    st.markdown("### 🎓 Researcher Contributions")
    contributions = [
        ("🔬 Research Concept & Problem Definition",
         "Identified the gap in code-review tools that report errors but don't teach. Research question: "
         "*Can an LLM-based system provide structured, beginner-friendly code feedback that improves learning?*"),
        ("📐 L.E.A.R.N. Framework (Original Design)",
         "Label · Example · Analogy · Rule · Note: the structure of every concept lesson and answer."),
        ("💡 C.O.D.E. Feedback Framework (Original Design)",
         "Cause · Output · Demo · Edit: the structure of every piece of code feedback, which reframes "
         "errors as learning moments and makes each one actionable."),
        ("🗺️ Python Curriculum Architecture",
         "A 15-module curriculum in four tiers (Foundations → Core Building Blocks → Advanced Topics → "
         "Precision & Safety), each with a lesson, a targeted challenge and adaptive feedback."),
        ("🤖 Adaptive Feedback System",
         "A layered pipeline: a review agent (free on Groq, or on Claude) that runs, lints and verifies "
         "code; pylint plus a single LLM call (local Ollama); and a rule-based fallback that works offline."),
        ("👤 Learner Profile & Personalisation",
         "An onboarding questionnaire (experience, topics covered, confidence with errors) that "
         "calibrates the tone of every prompt."),
        ("📊 Progress & Self-Assessment Tracking",
         "'I understood this / I need more practice' self-assessment instead of scores, aligned with "
         "metacognitive learning theory."),
        ("🧪 Evaluation Harness",
         "A labelled set of beginner bugs that measures how often each feedback mode finds the real "
         "problem and whether its fix works (see `eval/` in the repository)."),
    ]
    for title, desc in contributions:
        with st.expander(title):
            st.markdown(desc)
    st.markdown("---")
    st.markdown("### 🛠️ Technology Stack")
    c1, c2 = st.columns(2)
    c1.markdown("""
**UI** — Streamlit

**Code analysis** — pylint (JSON output) and a time-limited code runner

**AI** — tool-using review agent on Groq (free) or Claude, local Ollama, rule-based fallback
""")
    c2.markdown("""
**Retrieval** — keyword search over lessons and FAQ (no embeddings, deterministic)

**Storage** — JSON files with salted PBKDF2 password hashes

**Quality** — pytest suite and an evaluation harness
""")
