# PyLearn evaluation results

29 labelled cases: 12 crashes, 11 logic bugs, 6 correct programs. See `eval/run_eval.py` for how each column is scored.

| System | Found bug: crashes | Found bug: logic | Found bug: all | Right concept | Working fix | False alarms (clean code) | Avg turns | Cost / review | Time / review |
|---|---|---|---|---|---|---|---|---|---|
| pylint | 4/12 (33%) | 1/11 (9%) | 5/23 (22%) | 4/23 (17%) | n/a | 0/6 (0%) | – | – | – |
| traceback | 10/12 (83%) | 0/11 (0%) | 10/23 (43%) | 9/23 (39%) | n/a | 0/6 (0%) | – | – | – |
| agent-groq | 12/12 (100%) | 11/11 (100%) | 23/23 (100%) | 23/23 (100%) | 23/23 (100%) | 1/6 (17%) | 5.0 | $0.000 | 34s |

Runs: pylint 2026-12-08T20:20, traceback 2026-12-08T20:20, agent-groq 2026-12-09T11:44
