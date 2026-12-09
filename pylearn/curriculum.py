"""The PyLearn curriculum: 15 core modules plus extra topics, in the L.E.A.R.N. format.

L.E.A.R.N. = Label, Example, Analogy, Rule, Note.

This file is data only: it was moved out of the original single-file app.py
so the logic and the UI can be tested separately.
"""

# ─────────────────────────────────────────────────────────────────────────────
#  15 Learning Modules — full Python curriculum
# ─────────────────────────────────────────────────────────────────────────────
MODULES = [
    # ── 1. Variables & Data Types ────────────────────────────────────────────
    {
        "id": "M01",
        "title": "Variables & Data Types",
        "icon": "🧱",
        "tagline": "How Python stores and labels information",
        "learn": {
            "L": (
                "A **variable** is a named container that stores a value. "
                "You create one with `=`. Python has four basic data types:\n\n"
                "| Type | Keyword | Stores |\n"
                "|------|---------|--------|\n"
                "| Integer | `int` | Whole numbers: `42`, `-7` |\n"
                "| Float | `float` | Decimals: `3.14`, `-0.5` |\n"
                "| String | `str` | Text: `\"Alice\"`, `'hello'` |\n"
                "| Boolean | `bool` | Truth: `True` or `False` |"
            ),
            "E": (
                "```python\n"
                "name    = \"Alice\"   # str  — always in quotes\n"
                "age     = 21        # int  — whole number\n"
                "gpa     = 3.85      # float — decimal\n"
                "passed  = True      # bool — capital T!\n\n"
                "print(type(age))    # <class 'int'>\n"
                "print(name, \"is\", age, \"years old\")\n"
                "```"
            ),
            "A": (
                "Think of a variable like a **labeled box**. "
                "The variable name is the label written on the box (`age`), "
                "and the value is what you put inside (`21`). "
                "Python reads the label to find the right box whenever you use it."
            ),
            "R": (
                "**Python infers the type automatically** — you never write `int age = 21`. "
                "Just assign it. But the type matters: `\"21\"` (string) and `21` (integer) "
                "are different — you can't do math on the string version."
            ),
            "N": (
                "🚫 **Common mistake:** mixing up strings and numbers.\n\n"
                "```python\nage = \"21\"          # looks right, but it's a string!\n"
                "next_year = age + 1  # TypeError: can only concatenate str to str\n\n"
                "age = 21             # ✓ integer — now math works\n"
                "next_year = age + 1  # 22\n```"
            ),
        },
        "challenge_intro": "This code tries to calculate a student's GPA and print a summary. Can you spot what types each variable should be?",
        "challenge_code": "student_name = \"Maria\"\ncredits = 45\ngpa = 3.72\nis_full_time = True\n\nprint(student_name, \"has\", credits, \"credits and a GPA of\", gpa)\nprint(\"Full-time student:\", is_full_time)\nprint(\"Type of gpa:\", type(gpa))",
        "pylint_ids": [],
    },

    # ── 2. Strings ───────────────────────────────────────────────────────────
    {
        "id": "M02",
        "title": "Strings & String Methods",
        "icon": "🔡",
        "tagline": "Working with text in Python",
        "learn": {
            "L": (
                "A **string** (`str`) is any sequence of characters inside quotes — single `'` or double `\"`. "
                "Python strings come with dozens of built-in methods for searching, formatting, and transforming text."
            ),
            "E": (
                "```python\n"
                "name = \"harshitha bommi\"\n\n"
                "# f-string — modern way to embed variables\n"
                "msg = f\"Welcome, {name.title()}!\"\n\n"
                "# Common methods\n"
                "name.upper()           # 'HARSHITHA BOMMI'\n"
                "name.strip()           # removes surrounding spaces\n"
                "name.replace(\"bommi\", \"uco\")  # 'harshitha uco'\n"
                "name.split()           # ['harshitha', 'bommi']\n"
                "len(name)              # 16 (number of characters)\n\n"
                "# Indexing\n"
                "name[0]                # 'h'  (first character)\n"
                "name[-1]               # 'i'  (last character)\n"
                "name[0:9]              # 'harshitha' (slice)\n"
                "```"
            ),
            "A": (
                "A string is like a **train of carriages**: each carriage holds one character. "
                "Index `[0]` is the first carriage, `[-1]` is the last. "
                "Methods are like tools you run the entire train through — they give you a *new* train, "
                "they don't modify the original."
            ),
            "R": (
                "**Strings are immutable.** A method always returns a *new* string — it never changes the original.\n\n"
                "```python\nname = \"alice\"\nname.upper()       # returns 'ALICE' but name is still 'alice'\n"
                "name = name.upper()  # ✓ now name is 'ALICE'\n```"
            ),
            "N": (
                "🚫 **Common mistake:** calling a method but not saving the result.\n\n"
                "```python\ntext = \"  hello  \"\n"
                "text.strip()       # result thrown away!\n"
                "print(text)        # still '  hello  '\n\n"
                "text = text.strip()  # ✓ save the result\n"
                "print(text)          # 'hello'\n```"
            ),
        },
        "challenge_intro": "This code builds a formatted student ID string. Edit it to try different string methods and see what each one does.",
        "challenge_code": "first_name = \"harshitha\"\nlast_name  = \"bommi\"\n\n# Format the name properly\nfull_name = first_name.capitalize() + \" \" + last_name.capitalize()\nstudent_id = f\"ID: {full_name.upper()[:3]}-{len(full_name):03d}\"\n\nprint(f\"Student: {full_name}\")\nprint(f\"Student ID: {student_id}\")\nprint(f\"Name has {len(full_name)} characters\")",
        "pylint_ids": [],
    },

    # ── 3. Conditionals ───────────────────────────────────────────────────────
    {
        "id": "M03",
        "title": "Conditionals (if / elif / else)",
        "icon": "🔀",
        "tagline": "Making decisions in your code",
        "learn": {
            "L": (
                "A **conditional** tells Python to run a block of code *only when* a condition is `True`. "
                "`if` checks the first condition, `elif` checks alternatives, `else` catches everything that didn't match."
            ),
            "E": (
                "```python\n"
                "score = 85\n\n"
                "if score >= 90:\n"
                "    grade = 'A'\n"
                "elif score >= 80:\n"
                "    grade = 'B'    # ← this branch runs\n"
                "elif score >= 70:\n"
                "    grade = 'C'\n"
                "else:\n"
                "    grade = 'F'\n\n"
                "# Comparison operators: ==  !=  <  >  <=  >=\n"
                "# Boolean operators:   and  or  not\n"
                "if score >= 60 and score < 90:\n"
                "    print('Passing but not an A')\n"
                "```"
            ),
            "A": (
                "Think of `if/elif/else` like a **bouncer at a concert**. "
                "The bouncer checks conditions one by one from top to bottom. "
                "The moment one condition is `True`, that person gets in and the bouncer stops checking. "
                "`else` is the default — it covers everyone who didn't match any earlier rule."
            ),
            "R": (
                "**Conditions are checked top to bottom; the first `True` one wins and the rest are skipped.** "
                "Order matters — if you put `score >= 60` before `score >= 90`, "
                "an A student would be caught by the weaker condition first and never reach the A branch."
            ),
            "N": (
                "🚫 **Common mistake:** using `=` (assignment) instead of `==` (comparison).\n\n"
                "```python\nif score = 90:   # SyntaxError — you can't assign inside if\n"
                "if score == 90:  # ✓ comparison — are they equal?\n```\n\n"
                "Also watch for **dead code** — `if True:` always runs; "
                "`else:` below it can never run. pylint flags this as `W0125`."
            ),
        },
        "challenge_intro": "This letter-grade function has a logic gap — one range of scores won't produce the right output. Can you find and fix it?",
        "challenge_code": "def letter_grade(score):\n    if score >= 90:\n        return \"A\"\n    elif score >= 80:\n        return \"B\"\n    elif score >= 70:\n        return \"C\"\n    elif score >= 60:\n        return \"D\"\n    else:\n        return \"F\"\n\nprint(letter_grade(95))   # A\nprint(letter_grade(83))   # B\nprint(letter_grade(55))   # F",
        "pylint_ids": ["W0125"],
    },

    # ── 4. for Loops ─────────────────────────────────────────────────────────
    {
        "id": "M04",
        "title": "for Loops",
        "icon": "🔄",
        "tagline": "Repeating actions over a sequence",
        "learn": {
            "L": (
                "A **`for` loop** repeats a block of code once for every item in a sequence "
                "(a list, a string, a `range`, a dictionary...). "
                "Use it whenever you know *what* you're iterating over."
            ),
            "E": (
                "```python\n"
                "# Iterate over a list\n"
                "fruits = ['apple', 'banana', 'cherry']\n"
                "for fruit in fruits:\n"
                "    print(fruit)\n\n"
                "# range() — generate numbers\n"
                "for i in range(5):        # 0, 1, 2, 3, 4\n"
                "    print(i)\n\n"
                "# enumerate() — index AND value together\n"
                "for i, name in enumerate(['Alice', 'Bob'], start=1):\n"
                "    print(f'{i}. {name}')  # 1. Alice  /  2. Bob\n\n"
                "# Accumulate a total\n"
                "total = 0\n"
                "for n in [10, 20, 30]:\n"
                "    total += n\n"
                "print(total)   # 60\n"
                "```"
            ),
            "A": (
                "A `for` loop is like a **conveyor belt in a factory**: "
                "each item comes along one at a time, the same operation is applied, "
                "and it stops automatically when the belt is empty. "
                "You don't count items yourself — Python handles that."
            ),
            "R": (
                "**The loop variable takes on each item's value in turn.** "
                "After the loop finishes, it holds the *last* value it had — "
                "but only if the loop ran at least once. "
                "If the sequence is empty, the variable is never created."
            ),
            "N": (
                "🚫 **Common mistake:** using a loop variable *after* the loop "
                "when the sequence might be empty.\n\n"
                "```python\ndata = []\n"
                "for item in data:\n"
                "    last = item        # never runs!\n"
                "print(last)           # NameError — last was never created\n\n"
                "last = None           # ✓ safe default before the loop\n"
                "for item in data:\n"
                "    last = item\n"
                "print(last)           # None (safe)\n```"
            ),
        },
        "challenge_intro": "This code calculates the class average but is missing a step inside the loop. What value needs to be accumulated?",
        "challenge_code": "scores = [88, 72, 95, 61, 84]\ntotal = 0\n\nfor score in scores:\n    total += score\n\naverage = total / len(scores)\nprint(f\"Class average: {average:.1f}\")\n\n# Bonus: also print each score with its rank\nfor i, score in enumerate(sorted(scores, reverse=True), start=1):\n    print(f\"  Rank {i}: {score}\")",
        "pylint_ids": [],
    },

    # ── 5. while Loops ────────────────────────────────────────────────────────
    {
        "id": "M05",
        "title": "while Loops",
        "icon": "⏳",
        "tagline": "Repeating until a condition changes",
        "learn": {
            "L": (
                "A **`while` loop** keeps repeating its body *as long as* a condition stays `True`. "
                "Use it when you don't know in advance how many times you'll need to repeat — "
                "for example, waiting for valid user input or a sensor reading."
            ),
            "E": (
                "```python\n"
                "# Count up to 4\n"
                "count = 0\n"
                "while count < 5:\n"
                "    print(count)\n"
                "    count += 1       # MUST change count or loop runs forever!\n\n"
                "# break — exit immediately when condition met\n"
                "while True:\n"
                "    password = input('Enter password: ')\n"
                "    if password == 'secret':\n"
                "        print('Access granted!')\n"
                "        break        # exits the infinite loop\n\n"
                "# continue — skip to next iteration\n"
                "n = 0\n"
                "while n < 10:\n"
                "    n += 1\n"
                "    if n % 2 == 0:\n"
                "        continue     # skip even numbers\n"
                "    print(n)         # prints 1, 3, 5, 7, 9\n"
                "```"
            ),
            "A": (
                "A `while` loop is like a **vending machine**: it keeps asking "
                "'was the correct amount inserted?' on every button press. "
                "As long as the answer is no, it loops. The moment the condition "
                "is met (enough coins), it stops and dispenses. "
                "If you never insert coins, it waits forever — just like an infinite loop."
            ),
            "R": (
                "**Something inside the loop must eventually make the condition `False` (or `break`).** "
                "Forgetting to update the variable the condition tests is the #1 cause of "
                "infinite loops that freeze your program."
            ),
            "N": (
                "🚫 **Common mistake:** forgetting to update the loop variable.\n\n"
                "```python\ncount = 0\nwhile count < 5:\n"
                "    print(count)    # prints 0 forever — count never changes!\n\n"
                "count = 0\nwhile count < 5:\n"
                "    print(count)\n"
                "    count += 1      # ✓ loop ends after 5 iterations\n```\n\n"
                "If your program freezes, press **Ctrl+C** to stop it."
            ),
        },
        "challenge_intro": "This countdown function should print from n down to 1, then 'Blast off!' — but something makes it count wrong. Can you fix it?",
        "challenge_code": "def countdown(n):\n    while n > 0:\n        print(n)\n        n -= 1\n    print(\"Blast off! 🚀\")\n\ncountdown(5)",
        "pylint_ids": [],
    },

    # ── 6. Functions ─────────────────────────────────────────────────────────
    {
        "id": "M06",
        "title": "Functions & Return Values",
        "icon": "⚙️",
        "tagline": "Reusable blocks that do one job well",
        "learn": {
            "L": (
                "A **function** is a named, reusable block of code. "
                "You `def`ine it once and `call` it as many times as you need. "
                "Functions take *parameters* (inputs) and use `return` to send a result back."
            ),
            "E": (
                "```python\n"
                "def greet(name, greeting='Hello'):\n"
                "    \"\"\"Return a formatted greeting string.\"\"\"\n"
                "    return f'{greeting}, {name}!'\n\n"
                "print(greet('Alice'))          # Hello, Alice!\n"
                "print(greet('Bob', 'Hi'))      # Hi, Bob!\n\n"
                "# Without return — Python gives back None silently\n"
                "def square(n):\n"
                "    n * n             # ← calculated then thrown away!\n\n"
                "def square(n):        # ← corrected\n"
                "    return n * n\n\n"
                "print(square(5))      # 25\n"
                "```"
            ),
            "A": (
                "A function is like a **recipe card**: you write the recipe once "
                "(define the function), then follow it as many times as you cook "
                "(call the function). The ingredients you add are the *arguments*, "
                "and the finished dish is the *return value*. "
                "Without `return`, the kitchen makes the food but never serves it."
            ),
            "R": (
                "**Always use `return` to send a result back.** "
                "Without it, Python returns `None` — no error, no warning, just silence. "
                "This is one of the trickiest bugs because the code runs without crashing, "
                "but the caller gets `None` where they expected a value."
            ),
            "N": (
                "🚫 **Common mistake:** calculating without returning.\n\n"
                "```python\ndef area(w, h):\n    w * h          # computed, instantly discarded\n\n"
                "result = area(5, 3)\n"
                "print(result)         # None  ← not 15!\n\n"
                "def area(w, h):\n    return w * h   # ✓\n\n"
                "print(area(5, 3))     # 15\n```"
            ),
        },
        "challenge_intro": "This function should return the area of a circle but currently returns nothing. What's the missing keyword?",
        "challenge_code": "import math\n\ndef circle_area(radius):\n    \"\"\"Return the area of a circle with the given radius.\"\"\"\n    math.pi * radius ** 2    # calculated but not returned!\n\ndef circle_circumference(radius):\n    \"\"\"Return the circumference of a circle.\"\"\"\n    return 2 * math.pi * radius\n\nr = 5\nprint(f\"Area:          {circle_area(r)}\")\nprint(f\"Circumference: {circle_circumference(r):.2f}\")",
        "pylint_ids": ["W0104"],
    },

    # ── 7. Lists ─────────────────────────────────────────────────────────────
    {
        "id": "M07",
        "title": "Lists",
        "icon": "📋",
        "tagline": "Ordered collections of items",
        "learn": {
            "L": (
                "A **list** is an *ordered*, *mutable* (changeable) collection of items. "
                "Create one with square brackets `[]`. Lists can hold any mix of types, "
                "and their position (index) starts at 0."
            ),
            "E": (
                "```python\n"
                "scores = [88, 72, 95, 61]\n\n"
                "# Indexing\n"
                "scores[0]           # 88  (first)\n"
                "scores[-1]          # 61  (last)\n"
                "scores[1:3]         # [72, 95]  (slice)\n\n"
                "# Methods\n"
                "scores.append(99)   # add to end\n"
                "scores.remove(72)   # remove first 72\n"
                "scores.sort()       # sort in-place\n"
                "len(scores)         # number of items\n\n"
                "# List comprehension\n"
                "passing = [s for s in scores if s >= 70]\n"
                "squares = [x**2 for x in range(1, 6)]  # [1,4,9,16,25]\n"
                "```"
            ),
            "A": (
                "A list is like a **numbered queue at a coffee shop**: position matters, "
                "you can add/remove people anywhere, and you always know who is first (`[0]`) "
                "and who is last (`[-1]`). You can also slice the queue — "
                "'give me customers 2 through 4' — with `[1:4]`."
            ),
            "R": (
                "**Lists are mutable — methods like `.sort()` change the original in-place.** "
                "Use `sorted(list)` if you want a sorted *copy* and need to keep the original order.\n\n"
                "```python\noriginal = [3, 1, 2]\ncopy = sorted(original)  # [1, 2, 3] — original unchanged\noriginal.sort()          # original is now [1, 2, 3] too\n```"
            ),
            "N": (
                "🚫 **Common mistake:** confusing `list.sort()` (in-place, returns `None`) "
                "with `sorted(list)` (returns a new sorted list).\n\n"
                "```python\nscores = [3, 1, 2]\nresult = scores.sort()   # None! sort() returns nothing\nprint(result)            # None  ← not what you wanted\n\n"
                "result = sorted(scores)  # ✓ returns a new sorted list\nprint(result)            # [1, 2, 3]\n```"
            ),
        },
        "challenge_intro": "This grade tracker has a bug — one list operation works incorrectly for the way Python lists work. Can you find it?",
        "challenge_code": "grades = [85, 92, 78, 90, 88]\n\n# Add a new grade\ngrades.append(95)\n\n# Find the highest and lowest\nbest  = max(grades)\nworst = min(grades)\n\n# Sort a COPY (so original stays unsorted)\nsorted_grades = sorted(grades)\n\nprint(f\"All grades:   {grades}\")\nprint(f\"Sorted:       {sorted_grades}\")\nprint(f\"Best:  {best}  |  Worst: {worst}\")\nprint(f\"Average: {sum(grades)/len(grades):.1f}\")\n\n# List comprehension: grades above 89\nhonors = [g for g in grades if g >= 90]\nprint(f\"Honors grades: {honors}\")",
        "pylint_ids": [],
    },

    # ── 8. Dictionaries ───────────────────────────────────────────────────────
    {
        "id": "M08",
        "title": "Dictionaries",
        "icon": "📖",
        "tagline": "Storing data as key-value pairs",
        "learn": {
            "L": (
                "A **dictionary** maps *keys* to *values*. "
                "Create one with curly braces `{}`. "
                "Keys are usually strings; values can be anything. "
                "Unlike lists, you look things up by name — not by position."
            ),
            "E": (
                "```python\n"
                "student = {\n"
                "    'name':  'Alice',\n"
                "    'age':   21,\n"
                "    'major': 'Computer Science'\n"
                "}\n\n"
                "# Access\n"
                "student['name']              # 'Alice'\n"
                "student.get('phone', 'N/A')  # 'N/A' — safe, no KeyError\n\n"
                "# Add / update / delete\n"
                "student['gpa'] = 3.9         # add new key\n"
                "student['age'] = 22          # update existing\n"
                "del student['major']         # remove\n\n"
                "# Loop\n"
                "for key, value in student.items():\n"
                "    print(f'{key}: {value}')\n"
                "```"
            ),
            "A": (
                "A dictionary is like a **phone book**: you look up a *name* (key) "
                "to find a *number* (value). You don't need to know which page it's on — "
                "just the name. That's fundamentally different from a list, "
                "where you need to know the *position* (index 0, 1, 2...)."
            ),
            "R": (
                "**Keys must be unique.** Assigning the same key twice overwrites the value — "
                "no warning, no error.\n\n"
                "```python\nd = {'score': 85}\nd['score'] = 90    # silent overwrite — 85 is gone\nprint(d)           # {'score': 90}\n```"
            ),
            "N": (
                "🚫 **Common mistake:** using `dict['key']` when the key might not exist.\n\n"
                "```python\nstudent = {'name': 'Alice'}\nprint(student['phone'])        # KeyError — 'phone' not in dict\n\n"
                "print(student.get('phone', 'N/A'))  # ✓ 'N/A' — safe default\n```\n\n"
                "Always use `.get(key, default)` for keys that might be absent."
            ),
        },
        "challenge_intro": "This student record system uses a dictionary. Add code to safely retrieve the student's minor (which might not exist) and to loop through and print all their information.",
        "challenge_code": "student = {\n    \"name\": \"Harshitha\",\n    \"major\": \"Computer Science\",\n    \"gpa\": 3.9,\n    \"credits\": 60\n}\n\n# Safe access — won't crash if key is missing\nminor = student.get(\"minor\", \"Undecided\")\nprint(f\"Minor: {minor}\")\n\n# Add graduation year\nstudent[\"graduation\"] = 2026\n\n# Print all student info\nprint(\"\\n--- Student Record ---\")\nfor key, value in student.items():\n    print(f\"  {key.capitalize():15} {value}\")",
        "pylint_ids": [],
    },

    # ── 9. Error Handling ────────────────────────────────────────────────────
    {
        "id": "M09",
        "title": "Error Handling (try / except)",
        "icon": "⚠️",
        "tagline": "Keeping your program running when things go wrong",
        "learn": {
            "L": (
                "**Error handling** lets you catch problems at runtime and respond gracefully "
                "instead of crashing. Python uses `try` (risky code), `except` (what to do if it fails), "
                "and `finally` (always runs — clean-up)."
            ),
            "E": (
                "```python\n"
                "try:\n"
                "    number = int(input('Enter a number: '))\n"
                "    result = 100 / number\n"
                "    print(f'Result: {result}')\n"
                "except ValueError:\n"
                "    print('That is not a valid number!')\n"
                "except ZeroDivisionError:\n"
                "    print('Cannot divide by zero!')\n"
                "finally:\n"
                "    print('Done.')   # always runs\n\n"
                "# Common exceptions\n"
                "# ValueError       — wrong value: int('abc')\n"
                "# TypeError        — wrong type: 'a' + 1\n"
                "# ZeroDivisionError— 10 / 0\n"
                "# FileNotFoundError— open missing file\n"
                "# KeyError         — dict key missing\n"
                "# IndexError       — list index out of range\n"
                "```"
            ),
            "A": (
                "Error handling is like a **safety net under a trapeze artist**. "
                "The artist (your code) tries the move (risky operation). "
                "If they fall (exception), the net (except) catches them — "
                "the show goes on instead of ending in disaster. "
                "`finally` is the stage crew that cleans up regardless."
            ),
            "R": (
                "**Catch the most specific exception you can.** "
                "`except Exception:` catches everything including bugs you didn't mean to hide. "
                "Use `except ValueError:` when you expect that exact problem — "
                "let everything else crash loudly so you notice real bugs."
            ),
            "N": (
                "🚫 **Common mistake:** catching all exceptions and swallowing errors silently.\n\n"
                "```python\ntry:\n    result = risky_function()\nexcept:              # catches EVERYTHING — even typos!\n    pass             # silent failure — you'll never know what broke\n\n"
                "try:\n    result = risky_function()\nexcept ValueError as e:  # ✓ specific and informative\n    print(f'Value error: {e}')\n```"
            ),
        },
        "challenge_intro": "This division function crashes on bad input. Add error handling so it returns a helpful message instead of crashing.",
        "challenge_code": "def safe_divide(a, b):\n    try:\n        result = a / b\n        return f\"{a} / {b} = {result:.2f}\"\n    except ZeroDivisionError:\n        return \"Error: cannot divide by zero\"\n    except TypeError:\n        return \"Error: both inputs must be numbers\"\n\nprint(safe_divide(10, 2))    # 10 / 2 = 5.00\nprint(safe_divide(10, 0))    # Error: cannot divide by zero\nprint(safe_divide(10, \"x\"))  # Error: both inputs must be numbers",
        "pylint_ids": [],
    },

    # ── 10. File I/O ─────────────────────────────────────────────────────────
    {
        "id": "M10",
        "title": "File I/O",
        "icon": "📁",
        "tagline": "Reading and writing files safely",
        "learn": {
            "L": (
                "Python reads and writes files with `open()`. Always pair it with `with` — "
                "the `with` block closes the file automatically, even if an error occurs. "
                "Mode `'r'` reads, `'w'` writes (overwrites), `'a'` appends."
            ),
            "E": (
                "```python\n"
                "# Read a file\n"
                "with open('notes.txt', 'r', encoding='utf-8') as f:\n"
                "    content = f.read()       # whole file as string\n"
                "    # OR  lines = f.readlines()  # list of lines\n\n"
                "# Write a file (creates or overwrites)\n"
                "with open('output.txt', 'w', encoding='utf-8') as f:\n"
                "    f.write('Hello, file!\\n')\n\n"
                "# Append (adds to end)\n"
                "with open('log.txt', 'a', encoding='utf-8') as f:\n"
                "    f.write('New entry\\n')\n\n"
                "# Safe read — handles missing file\n"
                "try:\n"
                "    with open('data.txt', encoding='utf-8') as f:\n"
                "        data = f.read()\n"
                "except FileNotFoundError:\n"
                "    data = ''   # safe default\n"
                "```"
            ),
            "A": (
                "Opening a file in Python is like **checking out a library book**: "
                "you go to the library (`open()`), borrow the book, read or write notes, "
                "then return it when you leave (`with` closes it automatically). "
                "Without `with`, it's like forgetting to return the book — "
                "the file stays locked until your program ends."
            ),
            "R": (
                "**Always specify `encoding='utf-8'`.** "
                "Without it, Windows defaults to `cp1252` and macOS/Linux use `utf-8` — "
                "code that works on your Mac can crash on a classmate's Windows PC "
                "with a cryptic `UnicodeDecodeError`. UTF-8 is the universal standard."
            ),
            "N": (
                "🚫 **Common mistake:** opening files without specifying encoding.\n\n"
                "```python\nwith open('notes.txt') as f:          # risky — OS-dependent encoding\n    data = f.read()\n\n"
                "with open('notes.txt', encoding='utf-8') as f:  # ✓ safe everywhere\n    data = f.read()\n```\n\n"
                "pylint flags the first version as `W1514 — unspecified-encoding`."
            ),
        },
        "challenge_intro": "This file-reading function is missing the encoding specification — a common portability bug. Fix it, and notice how the safe version handles missing files.",
        "challenge_code": "def read_file(filename):\n    \"\"\"Read a text file and return its contents.\"\"\"\n    try:\n        with open(filename, \"r\", encoding=\"utf-8\") as f:\n            return f.read()\n    except FileNotFoundError:\n        return f\"(file '{filename}' not found)\"\n\ndef write_file(filename, content):\n    \"\"\"Write content to a text file.\"\"\"\n    with open(filename, \"w\", encoding=\"utf-8\") as f:\n        f.write(content)\n    return f\"Saved to {filename}\"\n\n# Demo\nprint(read_file(\"missing.txt\"))\nprint(write_file(\"test_output.txt\", \"Hello from PyLearn!\\n\"))\nprint(read_file(\"test_output.txt\"))",
        "pylint_ids": ["W1514"],
    },

    # ── 11. Classes & OOP ────────────────────────────────────────────────────
    {
        "id": "M11",
        "title": "Classes & OOP",
        "icon": "🏛️",
        "tagline": "Building your own data types with behaviour",
        "learn": {
            "L": (
                "A **class** is a blueprint for creating *objects* — custom data types that bundle "
                "together *attributes* (data) and *methods* (behaviour). "
                "OOP (Object-Oriented Programming) is the style of organising code around these objects."
            ),
            "E": (
                "```python\n"
                "class Student:\n"
                "    def __init__(self, name, gpa):   # constructor\n"
                "        self.name = name             # attribute\n"
                "        self.gpa  = gpa\n\n"
                "    def greet(self):                 # method\n"
                "        return f'Hi, I am {self.name} with GPA {self.gpa}'\n\n"
                "    def is_honors(self):\n"
                "        return self.gpa >= 3.5\n\n"
                "# Create instances (objects)\n"
                "alice = Student('Alice', 3.8)\n"
                "print(alice.greet())       # Hi, I am Alice with GPA 3.8\n"
                "print(alice.is_honors())   # True\n\n"
                "# Inheritance\n"
                "class GradStudent(Student):\n"
                "    def __init__(self, name, gpa, thesis):\n"
                "        super().__init__(name, gpa)\n"
                "        self.thesis = thesis\n"
                "```"
            ),
            "A": (
                "A class is like an **architectural blueprint**: the blueprint describes a house "
                "(the class), but you can build many individual houses from it (the objects/instances). "
                "Each house has its own address and colour (`self.name`, `self.gpa`), "
                "but they all share the same floor plan (the methods defined in the class)."
            ),
            "R": (
                "**Every method in a class must have `self` as its first parameter.** "
                "`self` is the reference to *this specific object* — it's how the method "
                "knows which instance's data to read or change. "
                "Python passes it automatically; you never pass it when calling the method."
            ),
            "N": (
                "🚫 **Common mistake:** forgetting `self` in the method signature or `self.` when accessing attributes.\n\n"
                "```python\nclass Dog:\n    def __init__(self, name):\n        name = name       # ← stores in local variable, not self!\n\n"
                "class Dog:\n    def __init__(self, name):\n        self.name = name  # ✓ stored on the object\n\n"
                "    def speak(self):              # ← self required\n        return f'{self.name} says Woof!'\n```"
            ),
        },
        "challenge_intro": "This BankAccount class is missing a method. The withdraw method should also check that the balance never goes negative — complete it.",
        "challenge_code": "class BankAccount:\n    def __init__(self, owner, balance=0):\n        self.owner   = owner\n        self.balance = balance\n\n    def deposit(self, amount):\n        if amount > 0:\n            self.balance += amount\n            return f\"Deposited ${amount:.2f}. Balance: ${self.balance:.2f}\"\n        return \"Deposit amount must be positive.\"\n\n    def withdraw(self, amount):\n        if amount > self.balance:\n            return f\"Insufficient funds. Balance: ${self.balance:.2f}\"\n        if amount <= 0:\n            return \"Withdrawal must be positive.\"\n        self.balance -= amount\n        return f\"Withdrew ${amount:.2f}. Balance: ${self.balance:.2f}\"\n\n    def __str__(self):\n        return f\"Account({self.owner}, ${self.balance:.2f})\"\n\nacc = BankAccount(\"Alice\", 100)\nprint(acc.deposit(50))\nprint(acc.withdraw(30))\nprint(acc.withdraw(200))\nprint(acc)",
        "pylint_ids": [],
    },

    # ── 12. Modules & Imports ────────────────────────────────────────────────
    {
        "id": "M12",
        "title": "Modules & Imports",
        "icon": "📦",
        "tagline": "Using Python's standard library and your own files",
        "learn": {
            "L": (
                "A **module** is a `.py` file containing reusable functions, classes, and constants. "
                "Python ships with hundreds of built-in modules — the 'standard library'. "
                "Use `import` to bring them into your code."
            ),
            "E": (
                "```python\n"
                "import math\n"
                "print(math.pi)          # 3.14159...\n"
                "print(math.sqrt(16))    # 4.0\n\n"
                "from math import pi, sqrt   # import specific names — no prefix needed\n"
                "print(sqrt(25))             # 5.0\n\n"
                "import random\n"
                "random.randint(1, 6)        # roll a die\n"
                "random.choice(['a','b','c'])# pick one randomly\n\n"
                "from datetime import datetime\n"
                "print(datetime.now().strftime('%Y-%m-%d'))\n\n"
                "# Useful standard modules\n"
                "# math, random, os, datetime, json, re, sys, collections\n"
                "```"
            ),
            "A": (
                "The standard library is like a **toolbox that came with your house**: "
                "hundreds of specialised tools (modules) already included. "
                "`import math` is like opening the maths drawer; "
                "`from math import sqrt` is like taking out just the calculator. "
                "You don't write `sqrt` from scratch — Python already built it."
            ),
            "R": (
                "**Only import what you use.** An import you never call is dead code — "
                "pylint flags it as `W0611 (unused-import)`. "
                "Keep imports at the top of the file and remove anything you don't need."
            ),
            "N": (
                "🚫 **Common mistake:** importing a module but never using it, "
                "or importing everything with `*`.\n\n"
                "```python\nimport os        # ← never used in this file\nfrom math import *  # ← pollutes namespace with 40+ names\n\n"
                "import math      # ✓ import only what you need\nprint(math.sqrt(9))\n```"
            ),
        },
        "challenge_intro": "This script uses several standard library modules. Try modifying it to use a module you haven't tried before — check what `datetime` or `collections` can do.",
        "challenge_code": "import math\nimport random\nimport os\nfrom datetime import datetime\n\n# math examples\nprint(f\"Pi:          {math.pi:.4f}\")\nprint(f\"sqrt(144):   {math.sqrt(144):.0f}\")\nprint(f\"log10(1000): {math.log10(1000):.0f}\")\n\n# random examples\nnumbers = list(range(1, 11))\nrandom.shuffle(numbers)\nprint(f\"Shuffled:    {numbers}\")\nprint(f\"Random pick: {random.choice(numbers)}\")\n\n# datetime\nnow = datetime.now()\nprint(f\"Today:       {now.strftime('%Y-%m-%d')}\")\n\n# os\nprint(f\"Working dir: {os.getcwd()}\")",
        "pylint_ids": ["W0611"],
    },

    # ── 13. Scope & Undefined Variables ──────────────────────────────────────
    {
        "id": "M13",
        "title": "Scope & Undefined Variables",
        "icon": "🔭",
        "tagline": "Where variables live and why order matters",
        "learn": {
            "L": (
                "**Scope** is the region of code where a variable exists and can be read. "
                "Python searches for a name in this order: "
                "**L**ocal → **E**nclosing → **G**lobal → **B**uilt-in (LEGB). "
                "A `NameError` means Python searched all four and found nothing."
            ),
            "E": (
                "```python\n"
                "x = 10          # GLOBAL — visible everywhere\n\n"
                "def show():\n"
                "    y = 20      # LOCAL — only inside show()\n"
                "    print(x)    # ✓ can see global x\n"
                "    print(y)    # ✓ can see local y\n\n"
                "show()\n"
                "print(y)        # NameError! y doesn't exist here\n\n"
                "# Using before defining\n"
                "print(count)    # NameError — not defined yet\n"
                "count = 0\n\n"
                "# Loop variable risk\n"
                "data = []\n"
                "last = None     # ✓ safe default\n"
                "for item in data:\n"
                "    last = item # never runs if data is empty\n"
                "print(last)     # None — safe\n"
                "```"
            ),
            "A": (
                "Scope is like **office floors in a building**: a local variable lives only on its own floor (function). "
                "From that floor, you can see the ground floor (globals) below, "
                "but someone on the ground floor can't see up to your private office. "
                "Python always starts looking on the current floor before checking downward."
            ),
            "R": (
                "**Variables must be assigned before they are used — Python reads top-to-bottom.** "
                "A variable created inside a function or loop only exists there. "
                "Referencing it outside causes a `NameError` — not a warning, a crash."
            ),
            "N": (
                "🚫 **Common mistake #1:** typo creates a new variable instead of using the intended one.\n\n"
                "```python\nstudent_score = 95\nprint(stuednt_score)  # NameError — typo, not the same name!\n```\n\n"
                "🚫 **Common mistake #2:** relying on a loop variable after an empty loop.\n\n"
                "```python\nfor item in []:    # body never runs\n    result = item\nprint(result)      # NameError!\n\n"
                "result = None      # ✓ initialise before loop\n```"
            ),
        },
        "challenge_intro": "This code has two scope-related issues — a variable used before it's defined, and a loop variable risk. Can you spot and fix both?",
        "challenge_code": "def calculate_average(numbers):\n    total = 0\n    last_value = None   # safe default before loop\n    for n in numbers:\n        total += n\n        last_value = n\n    if not numbers:\n        return 0, None\n    return total / len(numbers), last_value\n\nscores = [88, 72, 95, 61, 84]\navg, last = calculate_average(scores)\nprint(f\"Average:    {avg:.1f}\")\nprint(f\"Last score: {last}\")\n\n# Empty list — should not crash\navg2, last2 = calculate_average([])\nprint(f\"Empty avg:  {avg2}, last: {last2}\")",
        "pylint_ids": ["E0602", "W0631"],
    },

    # ── 14. Syntax Rules ─────────────────────────────────────────────────────
    {
        "id": "M14",
        "title": "Python Syntax Rules",
        "icon": "📐",
        "tagline": "The grammar rules Python insists on",
        "learn": {
            "L": (
                "**Syntax** is the grammar of Python — the exact rules it needs to read your code. "
                "A `SyntaxError` means Python couldn't parse what you wrote. "
                "**Nothing in your file runs** until every syntax error is fixed."
            ),
            "E": (
                "```python\n"
                "# Rule 1: colon after every block header\n"
                "if x > 0:          # ← required\n"
                "    print(x)\n\n"
                "# Rule 2: consistent indentation (4 spaces standard)\n"
                "def greet():\n"
                "    print('Hello') # inside function\n"
                "print('Done')      # outside function\n\n"
                "# Rule 3: match all brackets and quotes\n"
                "data = [1, 2, 3]   # ✓\n"
                "# data = [1, 2, 3  # SyntaxError: unclosed '['\n\n"
                "# Rule 4: don't use keywords as variable names\n"
                "# for = 5          # SyntaxError\n"
                "# list = [1,2,3]   # shadows built-in — avoid\n"
                "count = 5          # ✓ use a descriptive name\n"
                "```"
            ),
            "A": (
                "Syntax is like **punctuation in English**: a missing comma changes meaning; "
                "a missing period confuses the reader. In Python, a missing colon after `if x > 0` "
                "confuses Python the same way. Unlike English, Python is exact — "
                "one missing character stops the entire program from running."
            ),
            "R": (
                "**Every block header (`if`, `for`, `while`, `def`, `class`) must end with `:`** "
                "and the body below it must be indented consistently (4 spaces is the standard). "
                "Indentation *is* the structure in Python — there are no curly braces `{}`."
            ),
            "N": (
                "🚫 **Common trick:** Python flags the *line after* the real error — "
                "because it only notices something is wrong when it hits unexpected text.\n\n"
                "```python\ndef greet()       # ← real error here (missing colon)\n"
                "    print('hi')   # ← Python reports an error on THIS line\n\n"
                "def greet():      # ✓\n    print('hi')\n```\n\n"
                "Always check the flagged line **and the one above it**."
            ),
        },
        "challenge_intro": "This code has two syntax errors preventing it from running at all. Find both before you click Analyse — then fix them.",
        "challenge_code": "def describe_score(score):\n    if score >= 90:\n        grade = \"A\"\n    elif score >= 80:\n        grade = \"B\"\n    else:\n        grade = \"C or below\"\n    return grade\n\nsubjects = [\"Math\", \"Science\", \"English\"]\nfor subject in subjects:\n    s = 85\n    result = describe_score(s)\n    print(f\"{subject}: {result}\")",
        "pylint_ids": ["E0001"],
    },

    # ── 15. Function Calls & Arguments ───────────────────────────────────────
    {
        "id": "M15",
        "title": "Function Calls & Arguments",
        "icon": "📞",
        "tagline": "Calling functions with the right inputs",
        "learn": {
            "L": (
                "When you **call** a function, you pass *arguments* that match its *parameters*. "
                "Arguments can be *positional* (matched by order) or *keyword* (matched by name). "
                "Missing a required argument raises a `TypeError`."
            ),
            "E": (
                "```python\n"
                "def introduce(name, course, year=1):\n"
                "    print(f'{name} studies {course}, year {year}')\n\n"
                "introduce('Alice', 'CS', 2)              # positional\n"
                "introduce(name='Alice', course='CS')     # keyword (year → default 1)\n"
                "introduce('Alice', year=3, course='CS')  # mix — keyword can be any order\n\n"
                "# Too few arguments\n"
                "def add(a, b):\n"
                "    return a + b\n\n"
                "add(1)   # TypeError: add() missing 1 required argument: 'b'\n\n"
                "# *args — any number of positional args\n"
                "def total(*numbers):\n"
                "    return sum(numbers)\n\n"
                "print(total(1, 2, 3, 4, 5))  # 15\n"
                "```"
            ),
            "A": (
                "Calling a function is like **ordering at a restaurant**: "
                "the menu (function signature) lists what you must order (required parameters) "
                "and what's optional with a default (optional parameters). "
                "You can't skip required items — the kitchen (Python) won't know what to make. "
                "Keyword arguments are like saying 'no onions please' — "
                "you name exactly what you're specifying."
            ),
            "R": (
                "**Required parameters (no default value) must always be provided.** "
                "Optional parameters (with `=default`) can be skipped — Python uses the default. "
                "You can never pass *fewer* arguments than required parameters."
            ),
            "N": (
                "🚫 **Common mistake:** changing a function's parameters without updating every call.\n\n"
                "```python\n# You added a required parameter:\ndef greet(name, language):   # was greet(name)\n    ...\n\n"
                "greet('Alice')  # TypeError: missing 1 required argument: 'language'\n\n"
                "# Fix: either add a default or update the call\ndef greet(name, language='English'):  # ✓ default keeps old calls working\n    ...\n```"
            ),
        },
        "challenge_intro": "This set of function calls has one that passes the wrong number of arguments. Which call will crash, and why?",
        "challenge_code": "def calculate_grade(score, total, weight=1.0):\n    \"\"\"Return weighted percentage score.\"\"\"\n    percentage = (score / total) * 100 * weight\n    return round(percentage, 1)\n\n# These should all work\nprint(calculate_grade(45, 50))              # default weight\nprint(calculate_grade(45, 50, 0.3))         # with weight\nprint(calculate_grade(score=90, total=100)) # keyword args\n\n# Bonus: *args example\ndef average(*scores):\n    \"\"\"Return the average of any number of scores.\"\"\"\n    if not scores:\n        return 0\n    return sum(scores) / len(scores)\n\nprint(f\"Average: {average(88, 72, 95, 61, 84):.1f}\")",
        "pylint_ids": ["E1120"],
    },
]

MODULE_MAP = {m["id"]: m for m in MODULES}

TOTAL_MODULES = len(MODULES)

# Extra search words per lesson, so questions find the right module
MODULE_KEYWORDS = {
    "M01": "variable data type integer float string boolean assign value",
    "M02": "string text f-string method upper lower split slice index replace",
    "M03": "if elif else condition decision boolean comparison branch",
    "M04": "for loop range enumerate iterate sequence repeat",
    "M05": "while loop break continue infinite repeat condition",
    "M06": "function def return parameter call reuse",
    "M07": "list append sort sorted index slice remove",
    "M08": "dictionary dict key value get items lookup",
    "M09": "try except finally exception error handling valueerror zerodivisionerror",
    "M10": "file open read write with encoding utf-8 text file",
    "M11": "class object self init method attribute inheritance oop",
    "M12": "module import library math random datetime standard library",
    "M13": "scope local global nameerror undefined variable",
    "M14": "syntax colon indentation syntaxerror bracket quote parse",
    "M15": "argument parameter call positional keyword args typeerror missing",
}

# ── Extra lessons beyond the 15 core modules (work fully offline) ────────────
EXTRA_TOPICS = [
    {
        "id": "T01", "title": "Tuples", "icon": "📦",
        "tagline": "Ordered collections that can't be changed",
        "kw": "tuple immutable unpack parentheses fixed",
        "learn": {
            "L": ("A **tuple** is an ordered collection like a list, but it is **immutable** — "
                  "once created, it can't be changed. Create one with parentheses `()`."),
            "E": ("```python\n"
                  "point = (3, 4)\n"
                  "print(point[0])        # 3  (indexing works like a list)\n\n"
                  "x, y = point           # unpacking\n"
                  "print(x, y)            # 3 4\n\n"
                  "colors = (\"red\", \"green\", \"blue\")\n"
                  "for c in colors:\n"
                  "    print(c)\n\n"
                  "single = (5,)          # a one-item tuple needs a trailing comma\n"
                  "```"),
            "A": ("A tuple is like a **sealed envelope**: you can read what's inside and pass it around, "
                  "but you can't swap the contents. A list is a whiteboard you can keep erasing."),
            "R": ("**Tuples can't be changed.** Trying `point[0] = 10` raises a `TypeError`. "
                  "Use a tuple for data that shouldn't change (coordinates, RGB colours) "
                  "and a list for data that will."),
            "N": ("🚫 **Common mistake:** forgetting the trailing comma in a one-item tuple.\n\n"
                  "```python\n"
                  "not_a_tuple = (5)      # just the number 5 in brackets!\n"
                  "a_tuple = (5,)         # ✓ the comma makes it a tuple\n"
                  "print(type(not_a_tuple), type(a_tuple))\n"
                  "```"),
        },
        "code": ("point = (3, 4)\nx, y = point\nprint(f\"x={x}, y={y}\")\n"
                 "print(type((5)), type((5,)))\n# Try: point[0] = 10   <- what error do you get?\n"),
    },
    {
        "id": "T02", "title": "Sets", "icon": "🧮",
        "tagline": "Collections of unique items",
        "kw": "set unique duplicate union intersection membership",
        "learn": {
            "L": ("A **set** is an unordered collection of **unique** items. "
                  "Create one with `{}` around values, or `set()` for an empty set. "
                  "Use sets to remove duplicates and to test membership quickly."),
            "E": ("```python\n"
                  "nums = {1, 2, 2, 3, 3, 3}\n"
                  "print(nums)                  # {1, 2, 3}  — duplicates gone\n\n"
                  "nums.add(4)\n"
                  "nums.discard(1)\n\n"
                  "a = {1, 2, 3}\n"
                  "b = {3, 4, 5}\n"
                  "print(a | b)    # union        {1, 2, 3, 4, 5}\n"
                  "print(a & b)    # intersection {3}\n"
                  "print(a - b)    # difference   {1, 2}\n\n"
                  "print(2 in a)   # True — fast membership test\n"
                  "unique = list(set([1, 1, 2, 2, 3]))   # remove duplicates from a list\n"
                  "```"),
            "A": ("A set is like a **guest list**: each name appears once, and there's no seating order. "
                  "Checking \"is Alice on the list?\" is instant."),
            "R": ("**Sets have no order and no duplicates**, so you can't use an index like `s[0]`. "
                  "Use `in` to check membership and a `for` loop to go through the items."),
            "N": ("🚫 **Common mistake:** `{}` creates an empty **dictionary**, not an empty set.\n\n"
                  "```python\n"
                  "empty = {}          # ✗ this is a dict\n"
                  "empty = set()       # ✓ an empty set\n"
                  "print(type({}), type(set()))\n"
                  "```"),
        },
        "code": ("names = [\"Ana\", \"Ben\", \"Ana\", \"Cara\", \"Ben\"]\nunique = set(names)\n"
                 "print(unique)\nprint(len(unique), \"unique names\")\nprint(\"Ana\" in unique)\n"),
    },
    {
        "id": "T03", "title": "List Comprehensions", "icon": "⚡",
        "tagline": "Build a list in one readable line",
        "kw": "list comprehension comprehensions filter transform one-line",
        "learn": {
            "L": ("A **list comprehension** builds a new list in one line by transforming or filtering "
                  "items from another sequence. Pattern: "
                  "`[expression for item in sequence if condition]`."),
            "E": ("```python\n"
                  "nums = [1, 2, 3, 4, 5, 6]\n\n"
                  "squares = [n ** 2 for n in nums]            # [1, 4, 9, 16, 25, 36]\n"
                  "evens   = [n for n in nums if n % 2 == 0]   # [2, 4, 6]\n\n"
                  "# The longer for-loop version of squares:\n"
                  "squares2 = []\n"
                  "for n in nums:\n"
                  "    squares2.append(n ** 2)\n\n"
                  "words = [\"apple\", \"kiwi\", \"banana\"]\n"
                  "lengths = [len(w) for w in words]           # [5, 4, 6]\n"
                  "```"),
            "A": ("Think of an **assembly line in one step**: items go in on the left, each is "
                  "(optionally) checked by a filter and reshaped, and a finished list comes out."),
            "R": ("**Read it left to right:** \"give me *expression* for each *item* in *sequence* "
                  "(if *condition*)\". If it gets long or tricky, use a normal `for` loop — "
                  "clarity beats cleverness."),
            "N": ("🚫 **Common mistake:** putting the `if` in the wrong place. "
                  "A filter goes at the **end**; an `if/else` goes at the **front**.\n\n"
                  "```python\n"
                  "nums = [1, 2, 3, 4]\n"
                  "[n for n in nums if n > 2]                    # filter  → [3, 4]\n"
                  "[\"big\" if n > 2 else \"small\" for n in nums]    # if/else → front\n"
                  "```"),
        },
        "code": ("scores = [88, 72, 95, 61, 84]\npassing = [s for s in scores if s >= 70]\n"
                 "curved = [s + 5 for s in scores]\nprint(passing)\nprint(curved)\n"),
    },
    {
        "id": "T05", "title": "Recursion", "icon": "🪆",
        "tagline": "A function that calls itself",
        "kw": "recursion recursive base case factorial function calls itself",
        "learn": {
            "L": ("**Recursion** is when a function calls *itself* to solve a smaller version of the same "
                  "problem. Every recursive function needs a **base case** (when to stop) and a "
                  "**recursive case** (the call on a smaller problem)."),
            "E": ("```python\n"
                  "def factorial(n):\n"
                  "    if n == 0:                    # base case — stop here\n"
                  "        return 1\n"
                  "    return n * factorial(n - 1)   # recursive case — smaller problem\n\n"
                  "print(factorial(5))   # 120  (5 * 4 * 3 * 2 * 1)\n\n"
                  "def countdown(n):\n"
                  "    if n == 0:\n"
                  "        print(\"Go!\")\n"
                  "        return\n"
                  "    print(n)\n"
                  "    countdown(n - 1)\n\n"
                  "countdown(3)          # 3, 2, 1, Go!\n"
                  "```"),
            "A": ("Recursion is like **Russian nesting dolls**: to reach the smallest doll you open one, "
                  "and inside is a smaller version of the same problem — until you hit the tiny doll "
                  "that doesn't open (the base case)."),
            "R": ("**Write the base case first**, and make sure every call moves *closer* to it. "
                  "Without a base case the function calls itself forever and Python stops it with a "
                  "`RecursionError`."),
            "N": ("🚫 **Common mistake:** forgetting the base case.\n\n"
                  "```python\n"
                  "def bad(n):\n"
                  "    return n * bad(n - 1)   # ✗ never stops → RecursionError\n\n"
                  "def good(n):\n"
                  "    if n <= 1:              # ✓ base case\n"
                  "        return 1\n"
                  "    return n * good(n - 1)\n"
                  "```"),
        },
        "code": ("def sum_to(n):\n    if n == 0:\n        return 0\n    return n + sum_to(n - 1)\n\n"
                 "print(sum_to(4))   # 4 + 3 + 2 + 1 = 10\n"),
    },
]

TOPIC_MAP = {**MODULE_MAP, **{t["id"]: t for t in EXTRA_TOPICS}}
