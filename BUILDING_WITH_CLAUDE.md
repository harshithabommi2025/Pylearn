# How I built PyLearn v2 with Claude Code

I rebuilt PyLearn with help from Claude Code, an AI coding agent. I'm writing this down because people should know how much of this project the AI did and how much I did. It covers what I decided, what the agent wrote, how I checked its work, and the mistakes we found along the way.

> **Draft note for Harshitha:** Claude Code drafted this file from our session. Read it, fix anything you remember differently, and write your own reflections at the end before you publish it.

## Where I started

PyLearn v1 was my RCSA graduate project. It had 15 lessons in my L.E.A.R.N. format, pylint checks, and AI feedback in my C.O.D.E. format through Groq or a local Ollama model. It worked, but everything lived in one 3,500-line `app.py`. I had added later features by pasting in "patches", so some functions (`answer_question`, `build_kb`, `render_answer` and a few others) were defined two or three times, and only the last copy actually ran. There were no tests and no README.

## What I asked for

After an interview, a recruiter told me my profile needed three things: more hands-on work with Claude and coding agents, a public GitHub project with a clear README, and notes on how I worked with the agent. So I asked Claude Code to use PyLearn to close those gaps, and to suggest anything else that would make the project better. I gave it two rules. Nothing gets pushed or published without my OK, and big changes get proposed to me before they happen.

## Who did what

| Step | Who | Notes |
|---|---|---|
| The problem, the research question, L.E.A.R.N. and C.O.D.E., the curriculum | Me (in v1) | Same in v2. The lesson content was moved, not rewritten. |
| Reading the code and proposing a plan | Agent | It found the duplicate functions, and pointed out that the app wasn't using Claude at all. |
| Approving the plan | Me | |
| Splitting `app.py` into the `pylearn/` package | Agent | A script copied the lessons and FAQ by exact line numbers, so nothing was retyped. For each duplicated function it kept only the last copy, the one that was really running. |
| Designing the review agent (tools, loop, checking the fix) | Agent, based on my goal | My goal: feedback that catches logic bugs and never shows a student a fix that doesn't work. |
| Designing the evaluation and the 29 test programs | Agent | Every label is checked by running the code (more below). |
| Tests, CI, README, this file | Agent | |
| Reviewing the results and deciding what to publish | Me | I chose not to pay for the agent evaluation for now. |

## Decisions that mattered

- **No agent framework.** The loop in `pylearn/agent.py` is about 150 lines that call the Claude Messages API directly. I can walk through every line, students can see every step, and I can test it with a fake client.
- **Code checks the fix, not the model.** When Claude submits feedback, PyLearn runs the corrected program itself. If it fails, Claude gets the error and one more try. If it still fails, the student is told the fix couldn't be confirmed.
- **Feedback as JSON.** Claude has to fill in a strict schema, so the app can display the feedback and the evaluation can score it without trying to read paragraphs.
- **The free options stay.** It tries Claude first, then Groq, then Ollama, then my hand-written explanations. Common questions are still answered from my lessons with no API call at all.

## How I checked the work

- **36 automated tests.** They cover lesson search, prompts, pylint and the code runner (timeouts, input, finding the crash line), password storage, the agent loop (matching tool results to tool calls, the retry, refusals, API errors), answering questions, and two tests that click through the real Streamlit app.
- **I checked the labels before scoring anything.** `python eval/run_eval.py --check` runs every test program and confirms that crashing programs crash on the labelled line, logic-bug programs print a wrong answer, correct programs print the expected output, and every reference fix works.
- **Baselines first.** I scored pylint alone and Python's own error message before the agent, so the agent's numbers have something to compare against.

## Mistakes we caught

- **Wrong labels in the test set.** Four line labels were wrong. For example, a missing-colon bug was labelled line 1 when the `if` is on line 2, and an off-by-one `range` was labelled on the `print` line instead of the `range` line. One concept keyword (`/`) would have matched almost any explanation. We fixed them and added `--check` so a bad label can't quietly throw off a score.
- **Scoring that was too easy.** At first, pointing at the line where a crash *shows up* counted as finding the bug. That gave Python's error message credit for line 5 when the real mistake (a `print` where there should be a `return`) was on line 2. Now it has to be the line that causes the bug, give or take one. The error-message baseline went from 12/12 crashes to 10/12, which is the honest number.
- **A test that passed for the wrong reason.** The fake API client saved a reference to the conversation list instead of a copy. The loop kept adding to that list, so one test was looking at later messages than it meant to. The fake now saves a copy on every call.
- **A UI test typing in the wrong box.** After logging in, the sidebar's API key fields came after the question box, so "the last text box" was actually a key field. The test now finds the question box by name.
- **Login detection.** At first the app only noticed an API key, not a sign-in made with `ant auth login`. Now it detects both, and the tests are set up so they can never call the real API on a signed-in computer.
- **Passwords.** v1 saved plain SHA-256 password hashes with no salt. v2 uses salted PBKDF2, and old accounts get upgraded the next time they log in.

## What I'd do next

- Run the agent evaluation if I get API credits (it uses the paid Claude API, so I haven't run it), ideally at two or three effort levels to compare quality, time and cost.
- Add more logic-bug examples written by real students.
- Run a small study comparing how students learn with C.O.D.E. feedback versus plain error messages.

## My reflections

*(Harshitha: add two or three sentences in your own words. For example: what surprised you about working with the agent, where you disagreed with it, and what you'd do differently.)*
