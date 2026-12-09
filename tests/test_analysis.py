from pylearn.analysis import analyze_code, run_code
from pylearn.explanations import code_feedback


def test_pylint_finds_undefined_variable():
    ids = {f["message-id"] for f in analyze_code("print(message)\n")}
    assert "E0602" in ids


def test_pylint_clean_code():
    assert analyze_code("x = 1\nprint(x)\n") == []


def test_run_code_success():
    r = run_code("print('hi')")
    assert r["ok"] and r["stdout"].strip() == "hi"


def test_run_code_reports_exception_and_line():
    r = run_code("a = 1\nb = 0\nprint(a / b)\n")
    assert not r["ok"]
    assert r["error_type"] == "ZeroDivisionError" and r["error_line"] == 3


def test_run_code_times_out():
    r = run_code("while True:\n    pass\n", timeout=1)
    assert r["timed_out"]


def test_run_code_feeds_stdin():
    r = run_code("name = input()\nprint('hi', name)", stdin="Ana\n")
    assert r["stdout"].strip() == "hi Ana"


def test_run_code_can_be_disabled(monkeypatch):
    monkeypatch.setenv("PYLEARN_ALLOW_RUN", "0")
    assert run_code("print(1)")["ran"] is False


def test_rule_based_feedback():
    fb = code_feedback([{"line": 1, "message-id": "E0602", "message": "x"}], {"level": "complete beginner"})
    assert "Undefined Variable" in fb and "C — Cause" in fb
    assert "clean" in code_feedback([], {}, "M01")
