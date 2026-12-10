# Notes for Claude Code

I work on PyLearn with Claude Code. This file tells the agent how the project works and what my rules are. It loads at the start of every session.

## The project

PyLearn is a Python tutor for beginners, built with Streamlit. `app.py` is only the interface. All the logic is in `pylearn/`, which has no Streamlit code so it can be tested on its own.

- `pylearn/agent.py`: the review agent loop. It's a manual tool-use loop over simple content blocks.
- `pylearn/groq_agent.py`: an adapter so the same loop runs on Groq's free API.
- `eval/`: 29 labelled beginner programs and the scoring script.

## Commands

```bash
.venv/bin/python -m pytest -q                       # all tests, offline, free
.venv/bin/python eval/run_eval.py --check           # verify eval labels
.venv/bin/python eval/run_eval.py                   # pylint + traceback baselines
.venv/bin/python eval/run_eval.py --system agent    # agent on free Groq (resumes if stopped)
.venv/bin/streamlit run app.py
```

## Rules

- Nothing should cost money by default. The app must work with no key at all. Groq's free tier runs the agent. Don't add paid API options.
- Tests never call a real API. Use the fakes in `tests/fakes.py` and `tests/test_groq_agent.py`.
- Never change an eval label to make a score look better. If a label is wrong, fix it, run `--check`, and say so in BUILDING_WITH_CLAUDE.md.
- The lesson text in `pylearn/curriculum.py` and `pylearn/faq.py` is my own writing. Don't rewrite it unless I ask.
- Don't push, publish or rewrite git history without asking me first.
- Propose big changes before making them.
