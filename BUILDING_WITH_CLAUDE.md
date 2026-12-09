# How PyLearn v2 was built with Claude Code

An honest log of turning PyLearn v1 (a working Streamlit prototype) into v2 with
Claude Code, an AI coding agent. It records who decided what, what the agent
produced, how the work was checked, and what was caught and fixed. It is
written for anyone who wants to know how much of this project was AI-assisted.

> **Draft note for Harshitha:** this file was drafted by Claude Code from the
> session log. Read it, correct anything that doesn't match your memory, and
> add your own reflections in the last section before you publish it.

## Where the project started

PyLearn v1 was my RCSA graduate project: 15 lessons in my L.E.A.R.N. format,
pylint analysis, and LLM feedback in my C.O.D.E. format through Groq or a local
Ollama model. It worked, but it had grown into one 3,500-line `app.py`. Later
features had been pasted in as "patches", so several functions
(`answer_question`, `build_kb`, `render_answer` and others) were defined two or
three times and only the last copy ran. There were no tests and no README.

## The brief I gave the agent

After an interview, a recruiter told me my profile needed more hands-on
agent-based work with Claude and coding agents, a public GitHub project with a
clear README, and notes on how I worked with the agent. I asked Claude Code to
use PyLearn to close those gaps and to suggest anything else that would make
the project more effective. I set two rules: nothing is pushed or published
without my OK, and large changes are proposed before they are made.

## How the work was split

| Step | Who | Notes |
|---|---|---|
| Problem, research question, L.E.A.R.N. and C.O.D.E. frameworks, curriculum | Me (v1) | Unchanged in v2. All lesson content was moved, not rewritten. |
| Reading the codebase and proposing a prioritized plan | Agent | It found the duplicated functions and that the app used no Claude features. |
| Approving the plan | Me | |
| Splitting `app.py` into the `pylearn/` package | Agent | Lesson and FAQ data was moved by a script that copied exact line ranges, so no content was retyped. Only the last (live) version of each duplicated function was kept. |
| Review agent design (tools, loop, fix verification) | Agent, from my goal | The goal was feedback that catches logic bugs and never shows a broken fix. |
| Evaluation design and the 29 labelled cases | Agent | Every label is machine-checked (see below). |
| Tests, CI, README, this file | Agent | |
| Reviewing results, running the paid agent evaluation, publishing | Me | |

## Key design decisions, and why

- **A manual tool-use loop, not a framework.** The agent loop in
  `pylearn/agent.py` is about 150 lines on the Claude Messages API. I can
  explain every line in an interview, every step is shown to the student, and
  the loop is tested with a scripted fake client.
- **The model's fix is verified by code, not by the model.** When Claude calls
  `submit_feedback`, PyLearn runs the corrected program itself. If it fails,
  the error goes back to Claude for one repair attempt, and the student is told
  if the fix could not be confirmed.
- **Structured output.** Feedback arrives as JSON through a strict tool schema,
  so the UI can render it and the evaluation can score it without parsing prose.
- **Keep the free paths.** Claude → Groq → Ollama → rule-based. The knowledge
  base still answers common questions instantly, without any API call.

## How the work was checked

- **36 automated tests**: retrieval, prompts, code analysis and the code runner
  (timeouts, stdin, exception line numbers), password storage, the agent loop
  (tool results matched to tool calls, the repair retry, refusals, API errors),
  question answering, and two UI smoke tests that drive the real Streamlit app.
- **The evaluation labels were tested before any model was scored.**
  `python eval/run_eval.py --check` runs every case and proves that crash cases
  crash on the labelled line, logic cases print a wrong answer, correct programs
  print the expected output, and every reference fix works.
- **Baselines first.** pylint alone and Python's own traceback were scored
  before the agent, so the agent's numbers have something to be compared with.

## Things that were caught and fixed along the way

- **Mislabelled evaluation cases.** While reviewing the cases, four line labels
  were wrong (for example, a missing-colon bug was labelled on line 1 when the
  `if` is on line 2, and an off-by-one `range` was labelled on the `print` line
  instead of the `range` line), and one concept keyword (`/`) would have
  matched almost any explanation. They were corrected, and the `--check` mode
  was added so a wrong label can never silently skew a score.
- **A too-generous metric.** The first scoring version accepted the line where
  a crash *appears* as "found the bug". That gave Python's traceback credit
  for pointing at line 5 when the real mistake (a `print` instead of `return`)
  was on line 2. Scoring now requires the root-cause line, give or take one.
  The traceback baseline dropped from 12/12 to 10/12 crashes, which is the
  honest number.
- **A test that passed for the wrong reason.** The fake API client stored a
  reference to the conversation list, which the loop keeps appending to, so a
  test was reading later messages than it meant to. The fake now snapshots the
  conversation on every call.
- **A UI test typing into the wrong box.** Once logged in, the sidebar's API-key
  fields came after the question box, so "the last text input" was a key
  field. The test now selects the input by its key.
- **Credentials.** The app first only noticed an API key, not a login made with
  `ant auth login`. It now detects both, and the tests are isolated so they can
  never call the real API from a signed-in machine.
- **Security clean-up.** v1 stored unsalted SHA-256 password hashes. v2 uses
  salted PBKDF2, and old accounts are upgraded the next time they log in.

## What I would do next

- Run the agent evaluation at two or three effort levels and compare quality,
  time and cost per review.
- Add more logic-bug cases written by real students.
- A small user study comparing learning with C.O.D.E. feedback against plain
  error messages.

## My reflections

*(Harshitha: add two or three sentences in your own words. For example, what
surprised you about working with the agent, where you disagreed with it, and
what you would do differently.)*
