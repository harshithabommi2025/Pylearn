# PyLearn

[![CI](https://github.com/harshithabommi2025/Pylearn/actions/workflows/ci.yml/badge.svg)](https://github.com/harshithabommi2025/Pylearn/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

PyLearn is a Python tutor for beginners. You paste in some code, maybe code a chatbot wrote for you, and it tells you what the code actually does and why it breaks.

I started it as my graduate research project in the Master's in Computer Science program at the University of Central Oklahoma, with Dr. Gowtham Mylarapu as my faculty mentor. While tutoring, I kept seeing the same thing: students could get working-looking code out of ChatGPT in seconds, but when it failed they had no idea why. Python's error messages tell you *what* went wrong, not *why*. And when code runs but gives the wrong answer, you get no message at all.

![A PyLearn lesson](docs/images/lesson.png)

## What it does

- **Lessons.** There are 15 modules, from variables up to classes. Each one follows a format I call **L.E.A.R.N.**: Label, Example, Analogy, Rule, Note. Every module ends with a short coding challenge.
- **Feedback on your code.** Each mistake is explained as **C.O.D.E.**: the Cause, the Output Python gave, a small Demo of the mistake, and the Edit that fixes it. The wording changes with your level, so a complete beginner gets simpler explanations than someone with a few months of practice.
- **A review agent.** An AI model reviews your code with tools instead of just guessing. By default it runs free on Groq (`openai/gpt-oss-120b`), and it can run on Claude instead if you have an Anthropic key. It can run your code, lint it, and look up the matching lesson. When it suggests a fix, PyLearn runs that fix itself before showing it to you. You can open "How the agent checked your code" to see every step it took.
- **Ask PyLearn.** You can ask any Python question. Common ones ("print vs return", "what does self mean") are answered from lessons I wrote, instantly and for free. Anything else goes to the AI.
- **It's free to use.** You don't need any paid key. A free Groq key turns on the agent. With no key at all, PyLearn uses pylint and explanations I wrote by hand.

What it can recognise depends on the mode. Without AI, pylint checks for 35 kinds of mistakes, and I wrote full C.O.D.E. explanations for the 9 most common ones. The agent isn't limited to a list: it runs the code and compares what it prints with what the task asks for, which is how it catches logic bugs.

## How the review agent works

```mermaid
flowchart LR
    S[Your code + the task] --> C{"Model<br/>(Groq or Claude)"}
    C -- run_code --> R[Runs it in a separate<br/>process, 5 s limit]
    C -- run_pylint --> P[pylint, beginner rules]
    C -- search_lessons --> K[PyLearn's lessons]
    R & P & K --> C
    C -- submit_feedback --> V{PyLearn runs<br/>the fixed code}
    V -- still broken --> C
    V -- works --> F[C.O.D.E. feedback<br/>+ a fix that runs]
```

A few decisions I made on purpose:

- **I wrote the loop myself** (`pylearn/agent.py`, about 150 lines) instead of using an agent framework. That way I can explain every line, and I can test it with a fake client without spending money.
- **One loop, two backends.** The loop uses the Claude Messages API format. A small adapter (`pylearn/groq_agent.py`) translates it to Groq's format, so the same tools and the same fix check run on a free model too. It also waits when Groq's free rate limit kicks in, and asks again when the model writes a broken tool call.
- **Feedback comes back as JSON** through a `submit_feedback` tool with a strict schema. The app and the evaluation both read the same structure, so nobody has to parse paragraphs of text.
- **I don't trust the model's fix.** PyLearn runs it. If it still fails, the model gets the error back and one more try. If it fails again, the student sees a warning that the fix couldn't be confirmed.
- **The free paths stay.** If the key is wrong or there's no internet, the lesson still works.

## Does it actually help? The evaluation

I wanted numbers instead of "it seems better", so I built a small test set in `eval/`. It has 29 short beginner programs, each with a different mistake (or none):

- 12 that crash
- 11 that run but print the wrong answer (logic bugs)
- 6 that are correct, to check that the reviewer doesn't invent problems

Each program is labelled with the line where the real mistake is, the concept behind it, and a correct version. Before scoring anything, `python eval/run_eval.py --check` runs every program to make sure the labels are right. Each crash has to happen on the labelled line, and each correct version has to print the expected output.

Then each feedback method is scored on four questions:

- **Found the bug:** did it point within one line of the real mistake? Pointing at the line where the crash shows up doesn't count if the mistake is somewhere else.
- **Right concept:** does the explanation name the right idea?
- **Working fix:** does the suggested code print exactly the right output?
- **False alarms:** did it report a problem in code that was fine?

Results so far:

| Method | Crashes found | Logic bugs found | Right concept | Working fix | False alarms |
|---|---|---|---|---|---|
| pylint only (PyLearn v1) | 4/12 (33%) | 1/11 (9%) | 4/23 (17%) | n/a | 0/6 |
| Python's own error message | 10/12 (83%) | 0/11 (0%) | 9/23 (39%) | n/a | 0/6 |
| Review agent on Groq (free) | **12/12 (100%)** | **11/11 (100%)** | **23/23 (100%)** | **23/23 (100%)** | 1/6 |

The first two rows are why I built the agent. My first version relied on pylint, and pylint missed two out of three crashing bugs. Neither method can see a logic bug at all.

The agent found every bug and every fix it gave printed the right answer. It took about 5 model turns and 34 seconds per program, and cost nothing on Groq's free tier. Some honest caveats:

- This is one run on 29 programs I wrote myself, so it's a small test, not proof.
- The one false alarm was a correct program where the task said "print the squares of 1 to 4". The agent decided the task wanted one number per line, not a list. That's partly my vague task wording, but it still counts against the agent.
- "Right concept" is a keyword match, so it's a rough check.
- I haven't run the Claude backend, because it costs money. `python eval/run_eval.py --system agent --backend claude` would add that row.

Run the free agent yourself with `python eval/run_eval.py --system agent`. It saves after every program, so if the free daily limit runs out, running it again picks up where it stopped. Per-program results, including every step the agent took, are in `eval/results/`.

## Running it

```bash
git clone https://github.com/harshithabommi2025/Pylearn.git
cd Pylearn
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

On a Mac you can also double-click **Start PyLearn.command**.

The app is free to run as is. To turn on the review agent and AI answers, get a free key at console.groq.com and paste it into **AI Settings** in the sidebar (or set `GROQ_API_KEY`). A local `ollama run phi3:mini` also gives AI answers, but not the agent.

If you have Anthropic API access, the agent can run on Claude instead. The app picks it up automatically from either of these:

- sign in once with `ant auth login`
- set `ANTHROPIC_API_KEY`

It uses `claude-opus-5-5` by default, and you can change that with `PYLEARN_CLAUDE_MODEL`.

> PyLearn runs student code in a separate process with a time limit. That's fine on your own computer, but it isn't a real sandbox. If you host it for other people, set `PYLEARN_ALLOW_RUN=0`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest -q
python eval/run_eval.py --check
```

There are 40 tests. They cover the lesson search, the prompts, the code runner (timeouts, input, finding the crash line), password storage, the agent loop and the Groq adapter. Two more tests click through the real app. The agent tests use scripted fake clients, so they run offline and cost nothing.

## Where things are

```
app.py                the Streamlit interface
pylearn/
  agent.py            the review agent loop
  groq_agent.py       runs the agent on Groq's free API
  llm.py              Claude, then Groq, then Ollama
  analysis.py         pylint and the code runner
  retrieval.py        searching the lessons and FAQ
  tutor.py            answering questions, generating lessons
  prompts.py          prompt templates
  explanations.py     hand-written C.O.D.E. feedback (no AI needed)
  curriculum.py       the 15 modules and extra topics
  faq.py              answers to common beginner questions
  storage.py          accounts and progress (salted password hashes)
eval/                 test programs, scoring script, results
tests/                pytest suite
```

## How I built version 2

I rebuilt this version with Claude Code, an AI coding agent. [BUILDING_WITH_CLAUDE.md](BUILDING_WITH_CLAUDE.md) covers what I decided, what the agent wrote, and the mistakes we caught along the way. [CLAUDE.md](CLAUDE.md) holds the project rules I gave the agent, which it reads at the start of every session.

## License

MIT. See [LICENSE](LICENSE).
