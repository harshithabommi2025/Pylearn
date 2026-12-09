"""Rule-based C.O.D.E. feedback: works with no AI model at all.

C.O.D.E. = Cause, Output, Demo, Edit. Each pylint message-id that beginners
commonly hit has a hand-written explanation; clean code gets a per-module
"what you did well" message.
"""

# ─────────────────────────────────────────────────────────────────────────────
#  Beginner-friendly names for pylint codes  (hides technical IDs from UI)
# ─────────────────────────────────────────────────────────────────────────────
FRIENDLY_NAMES = {
    "E0001": "Syntax Error",
    "E0101": "Return Outside Function",
    "E0102": "Duplicate Definition",
    "E0103": "Break/Continue Outside Loop",
    "E0104": "Return Outside Function",
    "E0105": "Yield Outside Function",
    "E0107": "Nonexistent Operator",
    "E0108": "Duplicate Argument",
    "E0110": "Abstract Class Instantiated",
    "E0112": "More Than One Star Expression",
    "E0601": "Variable Used Before Assignment",
    "E0602": "Undefined Variable",
    "E0603": "Undefined Name in __all__",
    "E0611": "Name Not Found in Module",
    "E1101": "Module Has No Such Member",
    "E1120": "Missing Required Argument",
    "E1121": "Too Many Arguments",
    "E1123": "Unexpected Keyword Argument",
    "E1124": "Argument Passed Twice",
    "E1125": "Missing Keyword Argument",
    "W0104": "Pointless Statement",
    "W0105": "Pointless String",
    "W0107": "Unnecessary Pass",
    "W0108": "Unnecessary Lambda",
    "W0120": "Else Without Break",
    "W0122": "Use of exec()",
    "W0123": "Use of eval()",
    "W0125": "Constant Condition in If",
    "W0401": "Wildcard Import",
    "W0611": "Unused Import",
    "W0612": "Unused Variable",
    "W0631": "Variable Used Before Loop Assignment",
    "W1514": "Missing Encoding in open()",
}

def friendly(mid):
    """Return a plain-English label for a pylint message-id."""
    return FRIENDLY_NAMES.get(mid, "Code Issue")

# ─────────────────────────────────────────────────────────────────────────────
#  C.O.D.E. explanations — per pylint message-id (rule-based fallback)
# ─────────────────────────────────────────────────────────────────────────────
CODE_EXPLANATIONS = {
    "E0001": (
        "**C — Cause**\n"
        "Python hit something it couldn't read — usually a missing colon, "
        "mismatched parenthesis, or wrong indentation.\n\n"
        "**O — Output**\n"
        "`SyntaxError: invalid syntax` — Python refuses to run *any* of your "
        "code until this is fixed.\n\n"
        "**D — Demo**\n"
        "```python\ndef greet()       # ← missing colon after the parenthesis\n"
        "    print('hi')   # Python never even gets here\n```\n\n"
        "**E — Edit**\n"
        "```python\ndef greet():      # ← add the colon ✓\n    print('hi')\n```\n"
        "*Tip: check the flagged line and the one just above it.*"
    ),
    "E0602": (
        "**C — Cause**\n"
        "You used a variable that Python has never seen before — it has no value yet.\n\n"
        "**O — Output**\n"
        "`NameError: name 'message' is not defined` — Python stops immediately.\n\n"
        "**D — Demo**\n"
        "```python\nprint(message)   # ← Python has no idea what 'message' is\n```\n\n"
        "**E — Edit**\n"
        "```python\nmessage = 'Hello!'   # ← define it first\nprint(message)       # now Python knows ✓\n```"
    ),
    "W0631": (
        "**C — Cause**\n"
        "A variable created inside a loop might never exist if the loop body never runs.\n\n"
        "**O — Output**\n"
        "`NameError: name 'i' is not defined` — happens when the list or range is empty.\n\n"
        "**D — Demo**\n"
        "```python\nfor i in range(0):   # empty range — loop body never runs\n    pass\nprint(i)             # ← i was never created!\n```\n\n"
        "**E — Edit**\n"
        "```python\ni = None             # ← safe default before the loop\nfor i in range(0):\n    pass\nprint(i)             # prints None safely ✓\n```"
    ),
    "W0104": (
        "**C — Cause**\n"
        "You calculated something but never saved or returned the result — Python discarded it.\n\n"
        "**O — Output**\n"
        "No crash, but the function returns `None` instead of the value you expected.\n\n"
        "**D — Demo**\n"
        "```python\ndef square(n):\n    n * n            # ← result computed then thrown away\n\nprint(square(5))   # prints: None\n```\n\n"
        "**E — Edit**\n"
        "```python\ndef square(n):\n    return n * n   # ← send the result back ✓\n\nprint(square(5))   # prints: 25\n```"
    ),
    "W1514": (
        "**C — Cause**\n"
        "You opened a file without specifying which character encoding to use.\n\n"
        "**O — Output**\n"
        "Works on your machine but may crash with `UnicodeDecodeError` on a different OS.\n\n"
        "**D — Demo**\n"
        "```python\nwith open('notes.txt') as f:   # encoding depends on the OS\n    data = f.read()              # risky on Windows / Linux\n```\n\n"
        "**E — Edit**\n"
        "```python\nwith open('notes.txt', encoding='utf-8') as f:   # ← always specify ✓\n    data = f.read()\n```"
    ),
    "W0125": (
        "**C — Cause**\n"
        "Your `if` condition is always True or always False — one branch can never execute.\n\n"
        "**O — Output**\n"
        "No crash, but part of your code is unreachable — a sign of a logic mistake.\n\n"
        "**D — Demo**\n"
        "```python\nif True:                 # always True — else is dead code\n    print('runs')\nelse:\n    print('never runs')  # ← unreachable!\n```\n\n"
        "**E — Edit**\n"
        "```python\ndebug = False            # use a real variable\nif debug:\n    print('debug mode')\nelse:\n    print('normal mode') # both branches reachable ✓\n```"
    ),
    "E1120": (
        "**C — Cause**\n"
        "You called a function but didn't provide all the values it requires.\n\n"
        "**O — Output**\n"
        "`TypeError: greet() missing 1 required positional argument: 'age'`\n\n"
        "**D — Demo**\n"
        "```python\ndef greet(name, age):\n    print(f'{name} is {age}')\n\ngreet('Alice')   # ← missing second argument!\n```\n\n"
        "**E — Edit**\n"
        "```python\ngreet('Alice', 20)   # ← pass ALL required arguments ✓\n```"
    ),
    "W0611": (
        "**C — Cause**\n"
        "You imported a module or name that you never actually used in the code.\n\n"
        "**O — Output**\n"
        "No crash — it's a warning. But it wastes memory and confuses readers.\n\n"
        "**D — Demo**\n"
        "```python\nimport os       # ← imported but never used\nimport math\nprint(math.pi)  # only math is used\n```\n\n"
        "**E — Edit**\n"
        "```python\nimport math     # ← remove unused imports ✓\nprint(math.pi)\n```"
    ),
    "W0612": (
        "**C — Cause**\n"
        "You assigned a value to a variable but never used that variable afterward.\n\n"
        "**O — Output**\n"
        "No crash — but the assignment is wasted work and may hide a bug.\n\n"
        "**D — Demo**\n"
        "```python\nresult = some_function()   # ← result assigned...\nprint('Done')              # ← ...but result never used!\n```\n\n"
        "**E — Edit**\n"
        "Either use `result`, or if intentionally ignoring the return value: `_ = some_function()`"
    ),
}

# Per-module generic C.O.D.E. feedback when pylint finds nothing wrong
MODULE_CLEAN_FEEDBACK = {
    "M01": (
        "**C — Cause**\nYou correctly assigned variables using appropriate data types. "
        "Python read every name and value without confusion.\n\n"
        "**O — Output**\nPython runs your code exactly as intended — each variable holds the right type "
        "and `type()` reports correctly.\n\n"
        "**D — Demo**\nYour own code is the demo here — each `=` assignment you wrote is correct syntax.\n\n"
        "**E — Edit**\nChallenge: try `type(42 + 3.0)` and `type(True + 1)` — what types does Python produce? 🎉"
    ),
    "M02": (
        "**C — Cause**\nYou used string operations and methods correctly. Python could read and process every string.\n\n"
        "**O — Output**\nAll string operations produced the expected text — no `AttributeError` or `TypeError`.\n\n"
        "**D — Demo**\nYour f-string formatting is a great example of clean, readable Python.\n\n"
        "**E — Edit**\nTry adding `.title()`, `.zfill(5)`, or `\":\".join([...])` to explore more string power. 🎉"
    ),
    "M03": (
        "**C — Cause**\nYour conditional logic uses real boolean expressions — no constant conditions.\n\n"
        "**O — Output**\nPython evaluates each branch correctly; no branch is dead code.\n\n"
        "**D — Demo**\nYour `elif` chain is a clean example of a complete decision tree.\n\n"
        "**E — Edit**\nTry adding a `not` operator or a compound `and`/`or` condition to deepen your understanding. 🎉"
    ),
    "M04": (
        "**C — Cause**\nYour `for` loop correctly iterates over the sequence and accumulates results.\n\n"
        "**O — Output**\nPython processes every item and the final result is correct.\n\n"
        "**D — Demo**\nYour use of `enumerate()` or `range()` shows good loop technique.\n\n"
        "**E — Edit**\nChallenge: rewrite your loop as a list comprehension — can you make it one line? 🎉"
    ),
    "M05": (
        "**C — Cause**\nYour `while` loop has a correct terminating condition — it won't run forever.\n\n"
        "**O — Output**\nThe loop runs the expected number of times and exits cleanly.\n\n"
        "**D — Demo**\nYour loop body correctly changes the condition variable on every iteration.\n\n"
        "**E — Edit**\nTry adding a `break` inside a `while True:` loop — a common real-world pattern. 🎉"
    ),
    "M06": (
        "**C — Cause**\nYour function correctly uses `return` to send a value back to the caller.\n\n"
        "**O — Output**\nThe caller receives the computed result instead of `None`.\n\n"
        "**D — Demo**\nYour `return` statement is exactly where it needs to be — after the calculation.\n\n"
        "**E — Edit**\nAdd a docstring and a default parameter to make your function more robust. 🎉"
    ),
    "M07": (
        "**C — Cause**\nYour list operations use correct syntax and the right methods for each task.\n\n"
        "**O — Output**\nPython modifies and queries the list as expected — no `IndexError` or `AttributeError`.\n\n"
        "**D — Demo**\nYour list comprehension (if you wrote one) is a great Pythonic idiom.\n\n"
        "**E — Edit**\nTry `zip()` to pair two lists together, or `filter()` with a lambda. 🎉"
    ),
    "M08": (
        "**C — Cause**\nYour dictionary uses `.get()` for safe key access and `.items()` to iterate.\n\n"
        "**O — Output**\nNo `KeyError` — the dictionary responds correctly to every operation.\n\n"
        "**D — Demo**\nUsing `.get(key, default)` is a best practice — it never crashes on a missing key.\n\n"
        "**E — Edit**\nTry a dictionary comprehension: `{k: v*2 for k, v in d.items()}` 🎉"
    ),
    "M09": (
        "**C — Cause**\nYour `try/except` block catches specific exceptions — exactly the right approach.\n\n"
        "**O — Output**\nInstead of crashing, the program returns a helpful error message.\n\n"
        "**D — Demo**\nCatching `ZeroDivisionError` and `TypeError` separately makes error messages precise.\n\n"
        "**E — Edit**\nAdd a `finally` block that always prints 'Operation complete.' regardless of outcome. 🎉"
    ),
    "M10": (
        "**C — Cause**\nYou correctly specified `encoding='utf-8'` — your file code works on any OS.\n\n"
        "**O — Output**\nThe file is read and written safely, with no encoding surprises.\n\n"
        "**D — Demo**\nThe `with open(...) as f:` pattern is best practice — it closes the file automatically.\n\n"
        "**E — Edit**\nTry reading a CSV file line-by-line with `f.readlines()` and splitting on commas. 🎉"
    ),
    "M11": (
        "**C — Cause**\nYour class correctly uses `__init__`, `self`, and method definitions.\n\n"
        "**O — Output**\nObjects are created and methods behave as expected.\n\n"
        "**D — Demo**\nYour `__str__` method makes the object print nicely — a key OOP best practice.\n\n"
        "**E — Edit**\nAdd a `@property` decorator or create a subclass that inherits from your class. 🎉"
    ),
    "M12": (
        "**C — Cause**\nYour imports are all used — no dead import weight in your code.\n\n"
        "**O — Output**\nAll imported names resolve correctly and the module functions work as expected.\n\n"
        "**D — Demo**\nUsing `from datetime import datetime` (importing just what you need) is clean style.\n\n"
        "**E — Edit**\nExplore `collections.Counter` — count item frequencies in one line. 🎉"
    ),
    "M13": (
        "**C — Cause**\nAll variables are defined before use, and loop variables have safe defaults.\n\n"
        "**O — Output**\nNo `NameError` — Python finds every variable when it needs it.\n\n"
        "**D — Demo**\nInitialising `last_value = None` before the loop is the correct defensive pattern.\n\n"
        "**E — Edit**\nTry intentionally triggering a `NameError` to see what the message looks like. 🎉"
    ),
    "M14": (
        "**C — Cause**\nYour syntax is perfect — colons, indentation, brackets, and quotes all match.\n\n"
        "**O — Output**\nPython parsed and ran your entire file without a `SyntaxError`.\n\n"
        "**D — Demo**\nYour consistent 4-space indentation is exactly the Python style standard (PEP 8).\n\n"
        "**E — Edit**\nTry deliberately removing a colon and see where Python flags the error vs. where the real mistake is. 🎉"
    ),
    "M15": (
        "**C — Cause**\nAll function calls supply the correct number and type of arguments.\n\n"
        "**O — Output**\nNo `TypeError: missing argument` — every call matches its function's signature.\n\n"
        "**D — Demo**\nUsing keyword arguments like `calculate_grade(score=90, total=100)` makes calls self-documenting.\n\n"
        "**E — Edit**\nDefine a function with `*args` and `**kwargs` — call it with 10 different arguments. 🎉"
    ),
}


GENERIC_EXPLANATION = (
    "**C — Cause**\nPylint flagged something unexpected here.\n\n"
    "**O — Output**\nThis may cause a crash or unexpected behaviour at runtime.\n\n"
    "**D — Demo**\nLook at the pylint message above — it points to the exact line.\n\n"
    "**E — Edit**\nReview that line for a typo, wrong indentation, or logic mistake."
)

DEFAULT_CLEAN_FEEDBACK = (
    "✅ **Your code is clean.**\n\n"
    "**C — Cause**\nYou applied the concept correctly.\n\n"
    "**O — Output**\nPython runs your code exactly as intended.\n\n"
    "**D — Demo**\nYour submitted code is already a good example.\n\n"
    "**E — Edit**\nChallenge yourself: extend this code with a new idea. 🎉"
)


def code_feedback(errors, profile, module_id=""):
    """Build C.O.D.E. feedback from pylint findings without calling any LLM."""
    if not errors:
        clean = MODULE_CLEAN_FEEDBACK.get(module_id, DEFAULT_CLEAN_FEEDBACK)
        return "✅ **Excellent! Your code is clean.**\n\n---\n" + clean

    level = profile.get("level", "beginner")
    out = [f"**C.O.D.E. Learning Feedback** — for a *{level}* programmer:\n"]
    seen = set()
    for e in errors[:5]:
        mid = e.get("message-id", "")
        line = e.get("line", "?")
        out.append(f"---\n### 📍 Line {line} — {friendly(mid)}\n")
        if mid in CODE_EXPLANATIONS and mid not in seen:
            out.append(CODE_EXPLANATIONS[mid])
            seen.add(mid)
        else:
            out.append(GENERIC_EXPLANATION)
    return "\n\n".join(out)
