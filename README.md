# PyLearn

[![CI](https://github.com/harshithabommi2025/Pylearn/actions/workflows/ci.yml/badge.svg)](https://github.com/harshithabommi2025/Pylearn/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

**An AI tutor that helps beginners understand Python code, including the code an AI assistant wrote for them.**

Beginners now get working-looking code from chatbots faster than they can understand it. When it breaks, Python's error messages and linters say *what* failed, not *why*, and they say nothing at all about code that runs but gives the wrong answer. PyLearn closes that gap: a student pastes code (or works through a lesson challenge), and a **Claude review agent** runs it, lints it, looks up the matching lesson, writes a corrected version, **proves the fix works**, and explains each mistake in a fixed teaching format.

*RCSA graduate research project, University of Central Oklahoma.*

---

## What it does

| Feature | How it works |
|---|---|
| **Claude review agent** | Claude calls tools in a loop: `run_code`, `run_pylint`, `search_lessons`, then `submit_feedback`. PyLearn re-runs the agent's corrected program and sends it back for repair if it still fails. The student can open "How the agent checked your code" to see every step. |
| **C.O.D.E. feedback** | Every problem is explained as **C**ause, **O**utput, **D**emo, **E**dit, personalised to the learner's level and confidence. |
| **15-module curriculum** | Lessons written in the **L.E.A.R.N.** format (Label, Example, Analogy, Rule, Note), each with a coding challenge. |
| **Ask PyLearn** | Answers questions from a built-in knowledge base first (instant, free, vetted), and only calls an LLM when no built-in answer fits. |
| **Learn any topic** | Generates a full L.E.A.R.N. lesson on any Python topic. |
| **Works without AI** | No key? PyLearn falls back to Groq, then a local Ollama model, then rule-based explanations. Every feature still works. |

## How the review agent works

```mermaid
flowchart LR
    S[Student code + task] --> C{Claude}
    C -- run_code --> R[Run in a separate<br/>process, 5 s limit]
    C -- run_pylint --> P[pylint, beginner rules]
    C -- search_lessons --> K[Lesson knowledge base]
    R & P & K --> C
    C -- submit_feedback --> V{PyLearn re-runs<br/>the corrected code}
    V -- still fails --> C
    V -- works --> F[C.O.D.E. feedback<br/>+ verified fix]
```

Design choices, and why:

- **A manual tool-use loop on the Messages API** (`pylearn/agent.py`, about 150 lines) rather than a framework, so every step is visible, logged and testable with a fake client.
- **Structured output through a `submit_feedback` tool** with a strict JSON schema. The UI renders it, and the evaluation scores it, without parsing free text.
- **Verify, don't trust.** The agent's fix is executed by PyLearn, not by the model. A failing fix goes back to Claude once with the error; if it still fails, the student is told the fix is unconfirmed.
- **Graceful degradation.** Claude → Groq → Ollama → rule-based. A broken key or no network never breaks a lesson.

## Evaluation

`eval/` holds **29 labelled beginner programs**: 12 that crash, 11 that run but give the wrong answer, and 6 correct programs that should get no complaints. Every label is machine-checked (`--check` proves crash cases crash on the labelled line, logic cases print the wrong answer, and each reference fix prints the expected output).

Each feedback system is scored on four things:

- **Found bug**: did it point within one line of the *root cause* (not just where the crash appears)?
- **Right concept**: does the explanation name the labelled concept?
- **Working fix**: does the suggested program print exactly the expected output?
- **False alarms**: did it report a crash or logic problem in correct code?

Baseline results (`python eval/run_eval.py`):

| System | Found bug: crashes | Found bug: logic | Right concept | Working fix | False alarms |
|---|---|---|---|---|---|
| pylint only (PyLearn v1) | 4/12 (33%) | 1/11 (9%) | 4/23 (17%) | n/a | 0/6 |
| Python's own traceback | 10/12 (83%) | 0/11 (0%) | 9/23 (39%) | n/a | 0/6 |
| **Claude review agent** | *run `python eval/run_eval.py --system agent`* | | | | |

The baselines show the gap the agent is meant to close: static analysis misses most real bugs, and no traceback exists for a logic bug. Full per-case results are in `eval/results/`.

## Run it

```bash
git clone https://github.com/harshithabommi2025/Pylearn.git
cd Pylearn
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

On a Mac you can also double-click **Start PyLearn.command**.

**AI setup (optional):** sign in once with `ant auth login` (the Anthropic CLI), or set `ANTHROPIC_API_KEY`, or paste a key into **AI Settings** in the sidebar. The model defaults to `claude-opus-5-5`; set `PYLEARN_CLAUDE_MODEL` to change it. A free Groq key or a local `ollama run phi3:mini` also work, without the agent.

> `run_code` executes student code in a separate, time-limited process. That is fine for a tool you run on your own machine, but it is not a security sandbox. Set `PYLEARN_ALLOW_RUN=0` before hosting PyLearn for other people.

## Tests

```bash
pip install -r requirements-dev.txt
pytest -q                               # 36 tests: retrieval, prompts, analysis, storage, agent loop, UI
python eval/run_eval.py --check         # verify the evaluation labels
```

The agent tests use a scripted fake client, so they check the loop (tool results matched to tool calls, the repair retry, refusals, API errors) without network access or cost. The UI tests drive the real Streamlit app with `streamlit.testing`.

## Project layout

```
app.py                Streamlit UI only
pylearn/
  agent.py            Claude review agent: tools, loop, fix verification
  llm.py              Claude → Groq → Ollama fallback chain
  analysis.py         pylint and the time-limited code runner
  retrieval.py        keyword search over lessons and FAQ
  tutor.py            question answering and lesson generation
  prompts.py          prompt builders, L.E.A.R.N. parser
  explanations.py     rule-based C.O.D.E. feedback (no AI needed)
  curriculum.py       15 modules + extra topics (data)
  faq.py              hand-written answers to common questions (data)
  storage.py          users and progress, salted PBKDF2 password hashes
eval/                 labelled cases, harness, results
tests/                pytest suite
BUILDING_WITH_CLAUDE.md   how this version was built with Claude Code
```

## Built with a coding agent

Version 2 was built with Claude Code. [BUILDING_WITH_CLAUDE.md](BUILDING_WITH_CLAUDE.md) records what I decided, what the agent wrote, and what was caught and fixed along the way.

## License

MIT, see [LICENSE](LICENSE).
