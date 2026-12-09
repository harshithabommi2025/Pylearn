"""Static and runtime checks on a student's code.

* ``analyze_code`` runs pylint with a beginner-focused rule set.
* ``run_code`` actually runs the code in a separate Python process, with a
  time limit, so feedback can be based on what Python really did (a crash,
  wrong output) and not only on what pylint guesses.

``run_code`` is a convenience for a learning tool that runs on your own
machine. It is NOT a security sandbox: do not expose it to untrusted users on
a public server. Set ``PYLEARN_ALLOW_RUN=0`` to switch it off.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

PYLINT_ENABLES = (
    "E0001,E0101,E0102,E0103,E0104,E0105,E0107,E0108,E0110,"
    "E0112,E0601,E0602,E0603,E0611,E0632,E0633,"
    "W0104,W0105,W0107,W0108,W0120,W0122,W0123,W0125,"
    "W0401,W0611,W0612,W0631,W1514,"
    "E1101,E1120,E1121,E1123,E1124,E1125"
)

MAX_OUTPUT_CHARS = 4000


class PylintMissing(RuntimeError):
    """pylint is not installed in the current environment."""


def analyze_code(code: str, timeout: int = 20) -> list[dict]:
    """Run pylint on ``code`` and return its findings as a list of dicts.

    Each finding has at least ``line``, ``message-id`` and ``message``.
    """
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "student.py"
        path.write_text(code, encoding="utf-8")
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pylint", "--output-format=json",
                 "--disable=all", f"--enable={PYLINT_ENABLES}", str(path)],
                capture_output=True, text=True, timeout=timeout, check=False,
            )
        except subprocess.TimeoutExpired:
            return []
        if "No module named pylint" in result.stderr:
            raise PylintMissing("pylint is not installed: pip install pylint")
        raw = result.stdout.strip()
        try:
            return json.loads(raw) if raw else []
        except json.JSONDecodeError:
            return []


def run_allowed() -> bool:
    return os.environ.get("PYLEARN_ALLOW_RUN", "1") != "0"


def _limit_resources():  # pragma: no cover - runs in the child process
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_CPU, (5, 5))              # seconds of CPU
        resource.setrlimit(resource.RLIMIT_FSIZE, (1_000_000, 1_000_000))  # 1 MB files
    except (ImportError, ValueError, OSError):
        pass


_TB_LINE = re.compile(r'File "[^"]*student\.py", line (\d+)')
_TB_ERROR = re.compile(r"^(\w+(?:Error|Exception|Interrupt|Exit)|StopIteration)\b:?\s?(.*)$")


def _truncate(text: str) -> str:
    if len(text) <= MAX_OUTPUT_CHARS:
        return text
    return text[:MAX_OUTPUT_CHARS] + "\n… (output truncated)"


def run_code(code: str, stdin: str = "", timeout: float = 5.0) -> dict:
    """Run ``code`` in a fresh Python process and report what happened.

    Returns a dict with ``ran``, ``ok``, ``stdout``, ``stderr``, ``timed_out``,
    ``error_type``, ``error_message`` and ``error_line``.
    """
    result = {"ran": False, "ok": False, "stdout": "", "stderr": "", "timed_out": False,
              "error_type": None, "error_message": None, "error_line": None}
    if not run_allowed():
        result["stderr"] = "Running code is switched off (PYLEARN_ALLOW_RUN=0)."
        return result

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "student.py"
        path.write_text(code, encoding="utf-8")
        env = {"PATH": os.environ.get("PATH", ""), "PYTHONIOENCODING": "utf-8",
               "PYTHONDONTWRITEBYTECODE": "1"}
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(path)],
                input=stdin, capture_output=True, text=True, timeout=timeout,
                cwd=tmp, env=env, check=False,
                preexec_fn=_limit_resources if os.name == "posix" else None,
            )
        except subprocess.TimeoutExpired as exc:
            result.update(ran=True, timed_out=True,
                          stdout=_truncate((exc.stdout or b"").decode("utf-8", "replace")
                                           if isinstance(exc.stdout, bytes) else (exc.stdout or "")),
                          error_type="Timeout",
                          error_message=f"The program was still running after {timeout:g} seconds "
                                        "(an infinite loop, or waiting for input?)")
            return result

    stderr = proc.stderr.replace(str(path), "student.py")
    result.update(ran=True, ok=proc.returncode == 0,
                  stdout=_truncate(proc.stdout), stderr=_truncate(stderr))
    if proc.returncode != 0:
        lines = [m.group(1) for m in _TB_LINE.finditer(stderr)]
        if lines:
            result["error_line"] = int(lines[-1])
        for line in reversed(stderr.strip().splitlines()):
            m = _TB_ERROR.match(line.strip())
            if m:
                result["error_type"], result["error_message"] = m.group(1), m.group(2)
                break
    return result


def check_code(code: str, stdin: str = "") -> dict:
    """pylint findings + the result of running the code, in one dict."""
    findings = analyze_code(code)
    return {
        "pylint": [{"line": f.get("line"), "id": f.get("message-id"), "message": f.get("message")}
                   for f in findings],
        "run": run_code(code, stdin=stdin),
    }
