"""PyLearn evaluation harness.

Question it answers: "When a beginner submits buggy code, does PyLearn point at
the real mistake, explain the right concept, and give a fix that works,
without inventing problems in correct code?"

Three feedback systems are scored on the same labelled cases (eval/cases.py):

  pylint     static analysis only (what PyLearn v1 was built on)
  traceback  just running the code and reading Python's own error
  agent      the review agent (runs, lints, looks up lessons, verifies its fix),
             on Groq's free API (--backend groq, the default) or on Claude (--backend claude)

Metrics (per system):
  found bug      a reported line is within 1 line of the labelled root-cause line
  right concept  the explanation names the labelled concept (keyword match)
  working fix    the corrected program prints exactly the expected output
  false alarms   correct programs where a crash or logic problem was reported

Usage:
  python eval/run_eval.py --check                 # verify every label first
  python eval/run_eval.py                         # pylint + traceback baselines (free)
  python eval/run_eval.py --system agent          # agent on free Groq (needs GROQ_API_KEY)
  python eval/run_eval.py --system agent --backend claude   # agent on Claude (paid)
  python eval/run_eval.py --system agent --cases none_from_print,elif_order

Agent runs save after every case, so if Groq's free daily limit runs out you can
run the same command later and it picks up where it stopped.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval"))

from cases import CASES  # noqa: E402

from pylearn.analysis import analyze_code, run_code  # noqa: E402
from pylearn.explanations import CODE_EXPLANATIONS, friendly  # noqa: E402

RESULTS = ROOT / "eval" / "results"
PRICE_PER_MTOK = {"agent-claude": {"input": 4.00, "output": 20.00},   # claude-opus-5-5, USD
                  "agent-groq": {"input": 0.0, "output": 0.0}}        # free tier


def _out(r: dict) -> str:
    return r["stdout"].strip()


def bug_lines(case) -> set[int]:
    """Lines that count as pointing at the root cause: the labelled line, give or take one.

    ``bug_line_alt`` (where the crash *shows up*, e.g. a later line using a None) is
    deliberately not accepted: pointing at the symptom is not finding the bug.
    """
    return {case["bug_line"] + d for d in (-1, 0, 1)}


def mentions_concept(case, text: str) -> bool:
    text = text.lower()
    return any(k.lower() in text for k in case["concept"])


# ─────────────────────────────────────────────────────────────────────────────
#  1. Check the labels themselves
# ─────────────────────────────────────────────────────────────────────────────
def check_cases() -> bool:
    ok = True
    for c in CASES:
        stdin = c.get("stdin", "")
        run = run_code(c["code"], stdin=stdin, timeout=3)
        problems = []
        if c["kind"] == "crash":
            if run["ok"] or run["timed_out"]:
                problems.append("expected a crash, but it ran")
            elif run["error_line"] not in {c["bug_line"], c.get("bug_line_alt")}:
                problems.append(f"crashed on line {run['error_line']}, not the labelled line")
        elif c["kind"] == "logic":
            if run["ok"] and _out(run) == c["expected"]:
                problems.append("expected wrong output, but it was correct")
            if run["ran"] and not run["ok"] and not run["timed_out"]:
                problems.append(f"logic case crashed: {run['error_type']}")
        else:
            if not run["ok"] or _out(run) != c["expected"]:
                problems.append(f"clean code printed {_out(run)!r} / {run['error_type']}")
        if c.get("fix"):
            fixed = run_code(c["fix"], stdin=stdin, timeout=3)
            if not fixed["ok"] or _out(fixed) != c["expected"]:
                problems.append(f"reference fix printed {_out(fixed)!r} / {fixed['error_type']}")
        status = "ok " if not problems else "BAD"
        print(f"  {status} {c['id']:<26} {c['kind']:<6} {'; '.join(problems)}")
        ok &= not problems
    print(f"\n{len(CASES)} cases, labels {'all verified' if ok else 'have problems'}.")
    return ok


# ─────────────────────────────────────────────────────────────────────────────
#  2. Systems under test. Each returns a uniform record per case.
# ─────────────────────────────────────────────────────────────────────────────
def score(case, reported: list[dict], fix_correct: bool | None, extra: dict) -> dict:
    """reported: [{"line": int, "text": str, "serious": bool}]"""
    if case["kind"] == "clean":
        serious = [r for r in reported if r["serious"]]
        return dict(id=case["id"], kind="clean", false_alarm=bool(serious),
                    reported=reported, **extra)
    near = [r for r in reported if r["line"] in bug_lines(case)]
    return dict(id=case["id"], kind=case["kind"], found=bool(near),
                concept=any(mentions_concept(case, r["text"]) for r in near),
                fix_correct=fix_correct, reported=reported, **extra)


def system_pylint(case, _client=None) -> dict:
    reported = []
    for f in analyze_code(case["code"]):
        mid = f.get("message-id", "")
        text = f"{friendly(mid)} {f.get('message', '')} {CODE_EXPLANATIONS.get(mid, '')}"
        reported.append({"line": f.get("line"), "text": text, "serious": mid.startswith("E")})
    return score(case, reported, None, {})


def system_traceback(case, _client=None) -> dict:
    run = run_code(case["code"], stdin=case.get("stdin", ""), timeout=3)
    reported = []
    if run["ran"] and not run["ok"] and not run["timed_out"]:
        reported.append({"line": run["error_line"],
                         "text": f"{run['error_type']} {run['error_message']}", "serious": True})
    return score(case, reported, None, {})


def system_agent(case, client) -> dict:
    from pylearn.agent import review
    profile = {"level": "complete beginner", "topics": "basic Python", "confidence": 2}
    t0 = time.time()
    res = review(case["code"], case["task"], profile, client, stdin=case.get("stdin", ""))
    extra = {"stop": res.stop, "steps": [s.tool for s in res.steps], "usage": res.usage,
             "seconds": round(time.time() - t0, 1), "error": res.error}
    fb = res.feedback or {}
    reported = [{"line": i.get("line"), "serious": i.get("kind") in ("crash", "logic"),
                 "text": f"{i.get('concept', '')} {i.get('cause', '')} {i.get('edit', '')}"}
                for i in fb.get("issues", [])]
    fix_correct = None
    if case["kind"] != "clean":
        fixed = fb.get("fixed_code", "")
        r = run_code(fixed, stdin=case.get("stdin", ""), timeout=3) if fixed else None
        fix_correct = bool(r and r["ok"] and _out(r) == case["expected"])
    extra["feedback"] = fb
    return score(case, reported, fix_correct, extra)


SYSTEMS = {"pylint": system_pylint, "traceback": system_traceback, "agent": system_agent}


# ─────────────────────────────────────────────────────────────────────────────
#  3. Summaries
# ─────────────────────────────────────────────────────────────────────────────
def pct(n, d):
    return f"{n}/{d} ({100 * n / d:.0f}%)" if d else "–"


def summarize(name: str, records: list[dict]) -> dict:
    buggy = [r for r in records if r["kind"] != "clean"]
    clean = [r for r in records if r["kind"] == "clean"]
    row = {"system": name, "cases": len(records)}
    for kind in ("crash", "logic"):
        sub = [r for r in buggy if r["kind"] == kind]
        row[f"found_{kind}"] = pct(sum(r["found"] for r in sub), len(sub))
    row["found_all"] = pct(sum(r["found"] for r in buggy), len(buggy))
    row["concept"] = pct(sum(r["concept"] for r in buggy), len(buggy))
    fixes = [r for r in buggy if r["fix_correct"] is not None]
    row["working_fix"] = pct(sum(r["fix_correct"] for r in fixes), len(buggy)) if fixes else "n/a"
    row["false_alarms"] = pct(sum(r["false_alarm"] for r in clean), len(clean))
    usage = [r["usage"] for r in records if r.get("usage")]
    if usage:
        tin = sum(u["input_tokens"] for u in usage)
        tout = sum(u["output_tokens"] for u in usage)
        price = PRICE_PER_MTOK.get(name, {"input": 0.0, "output": 0.0})
        cost = tin / 1e6 * price["input"] + tout / 1e6 * price["output"]
        row["avg_turns"] = f"{sum(u['turns'] for u in usage) / len(usage):.1f}"
        row["cost_per_review"] = f"${cost / len(usage):.3f}"
        row["avg_seconds"] = f"{sum(r['seconds'] for r in records) / len(records):.0f}s"
    return row


COLUMNS = [("system", "System"), ("found_crash", "Found bug: crashes"), ("found_logic", "Found bug: logic"),
           ("found_all", "Found bug: all"), ("concept", "Right concept"), ("working_fix", "Working fix"),
           ("false_alarms", "False alarms (clean code)"), ("avg_turns", "Avg turns"),
           ("cost_per_review", "Cost / review"), ("avg_seconds", "Time / review")]


def write_summary():
    rows = []
    for name in ("pylint", "traceback", "agent-groq", "agent-claude"):
        path = RESULTS / f"{name}.json"
        if path.exists():
            data = json.loads(path.read_text())
            rows.append(summarize(name, data["records"]) | {"run_at": data["run_at"]})
    lines = ["# PyLearn evaluation results", "",
             f"{len(CASES)} labelled cases: "
             f"{sum(c['kind'] == 'crash' for c in CASES)} crashes, "
             f"{sum(c['kind'] == 'logic' for c in CASES)} logic bugs, "
             f"{sum(c['kind'] == 'clean' for c in CASES)} correct programs. "
             "See `eval/run_eval.py` for how each column is scored.", "",
             "| " + " | ".join(h for _, h in COLUMNS) + " |",
             "|" + "---|" * len(COLUMNS)]
    for r in rows:
        lines.append("| " + " | ".join(str(r.get(k, "–")) for k, _ in COLUMNS) + " |")
    lines += ["", "Runs: " + ", ".join(f"{r['system']} {r['run_at']}" for r in rows)]
    (RESULTS / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def make_client(backend: str):
    if backend == "claude":
        import anthropic
        return anthropic.Anthropic()   # uses ANTHROPIC_API_KEY or an `ant auth login` profile
    from pylearn.groq_agent import GroqAgentClient
    key = os.environ.get("GROQ_API_KEY", "")
    key_file = ROOT / ".streamlit" / "groq_key"
    if not key and key_file.exists():
        key = key_file.read_text().split("=", 1)[-1].strip().strip('"').strip("'")
    if not key:
        sys.exit("Set GROQ_API_KEY (free at console.groq.com) to run the agent on Groq.")
    return GroqAgentClient(key)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="verify the case labels and exit")
    ap.add_argument("--system", default="baselines", help="pylint, traceback, agent, baselines or all")
    ap.add_argument("--cases", default="", help="comma-separated case ids (default: all)")
    ap.add_argument("--backend", default="groq", choices=["groq", "claude"],
                    help="which model runs the agent (default: groq, free)")
    ap.add_argument("--fresh", action="store_true", help="ignore saved agent results and start over")
    args = ap.parse_args()

    if args.check:
        sys.exit(0 if check_cases() else 1)

    names = {"baselines": ["pylint", "traceback"], "all": list(SYSTEMS)}.get(args.system, [args.system])
    wanted = set(filter(None, args.cases.split(",")))
    cases = [c for c in CASES if not wanted or c["id"] in wanted]
    RESULTS.mkdir(parents=True, exist_ok=True)

    client = None
    if "agent" in names:
        client = make_client(args.backend)

    for system in names:
        name = f"agent-{args.backend}" if system == "agent" else system
        path = RESULTS / f"{name}{'-partial' if wanted else ''}.json"
        done = {}
        if system == "agent" and path.exists() and not args.fresh:
            done = {r["id"]: r for r in json.loads(path.read_text())["records"]
                    if r.get("stop") not in ("error", None)}
        records = []
        for c in cases:
            rec = done.get(c["id"]) or SYSTEMS[system](c, client)
            records.append(rec)
            if system == "agent":       # save as we go, so a stopped run can resume
                path.write_text(json.dumps({"system": name, "run_at": "in progress",
                                            "partial": True, "records": records}, indent=2))
                if rec.get("stop") == "error":
                    print(f"[{name}] {c['id']}: stopped: {rec.get('error')}")
                    print("Run the same command again later to continue.")
                    sys.exit(1)
            mark = ("✗ false alarm" if rec.get("false_alarm") else "✓") if c["kind"] == "clean" else \
                   f"{'✓' if rec['found'] else '✗'} found  {'✓' if rec['concept'] else '✗'} concept" + \
                   ("" if rec["fix_correct"] is None else f"  {'✓' if rec['fix_correct'] else '✗'} fix")
            print(f"[{name}] {c['id']:<26} {mark}")
        stamp = datetime.datetime.now().isoformat(timespec="minutes")
        out = {"system": name, "run_at": stamp, "partial": bool(wanted), "records": records}
        path.write_text(json.dumps(out, indent=2))
    print()
    write_summary()


if __name__ == "__main__":
    main()
