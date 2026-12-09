"""Hand-written L.E.A.R.N. answers to the questions beginners ask most
("X vs Y" comparisons and common FAQs).

This file is data only: it was moved out of the original single-file app.py
so the logic and the UI can be tested separately.
"""

EXTRA_QA = [
    dict(id="while_vs_dowhile", topic="while vs do-while loops", module="M05", kind="compare",
         q="What is the difference between a while loop and a do-while loop?",
         kw="while do-while dowhile loop repeat condition",
         learn={
"L": """A **`while` loop** checks its condition *before* each run, so the body may run **zero times**. A **`do-while` loop** (in C, Java, JavaScript) checks *after* each run, so it always runs **at least once**. **Python has no do-while.**""",
"E": """```python
# while — checks first
count = 5
while count < 3:
    print("never runs")      # the condition is False from the start

# do-while style in Python: while True + break
while True:
    answer = input("Play again? (y/n) ")   # always runs once
    if answer == "n":
        break                              # the "after" check
```````````````""",
"A": """A `while` loop is a **bouncer checking tickets at the door** — no ticket, you never get in. A do-while is a **café that hands you a free sample first**, then asks if you want more.""",
"R": """Need the body to run **at least once** (menus, input checks)? Use `while True` + `break`. Otherwise use a normal `while`.""",
"N": """🚫 **Common mistake:** looking for a `do-while` keyword in Python. It doesn't exist — writing `do { ... } while (...)` gives a `SyntaxError`."""}),

    dict(id="function_vs_class", topic="function vs class", module="M11", kind="compare",
         q="What is the difference between a function and a class?",
         kw="function class method object def self attribute oop",
         learn={
"L": """A **function** is a reusable block of code that does *one job* (inputs in, result out). A **class** is a blueprint that bundles **data** (attributes) and **functions** (methods) together into objects.""",
"E": """```python
# Function — just does a job
def area(width, height):
    return width * height

# Class — holds data AND behaviour together
class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

print(area(3, 4))               # 12
print(Rectangle(3, 4).area())   # 12
``````````````""",
"A": """A function is a **recipe card**: follow the steps, get a dish. A class is a **blueprint for a kitchen**: it describes the equipment (data) *and* what each piece can do (methods), and you can build many kitchens from it.""",
"R": """One task → write a function. Something with its own data that does several related things (a student, a bank account) → write a class.""",
"N": """🚫 **Common mistake:** writing a class for something a simple function could do. If there's no data to remember, a function is enough."""}),

    dict(id="function_vs_loop", topic="function vs loop", module="M06", kind="compare",
         q="What is the difference between a function and a loop?",
         kw="function loop def for while repeat reuse",
         learn={
"L": """A **loop** *repeats* code (`for` / `while`). A **function** *packages* code under a name so you can *reuse* it. They work together: a function can contain a loop, and a loop can call a function.""",
"E": """```python
def total(numbers):          # function: a reusable job
    result = 0
    for n in numbers:        # loop: repeat for every item
        result += n
    return result

print(total([10, 20, 30]))   # 60
print(total([1, 2, 3]))      # 6  ← same function, reused
`````````````""",
"A": """A loop is a **washing-machine cycle**: it repeats the same steps until it's done. A function is the **button labelled "Wash"**: one name you can press from anywhere.""",
"R": """Repeating *within* one run → loop. Reusing the same logic in *different places* → function.""",
"N": """🚫 **Common mistake:** copy-pasting the same loop in several places. Put it inside a function and call that instead."""}),

    dict(id="for_vs_while", topic="for vs while loops", module="M04", kind="compare",
         q="What is the difference between a for loop and a while loop?",
         kw="for while loop iterate range repeat",
         learn={
"L": """Use a **`for` loop** when you know *what* you're looping over (a list, a range, a string). Use a **`while` loop** when you repeat *until a condition changes* and don't know how many times.""",
"E": """```python
for fruit in ["apple", "banana"]:   # known items → for
    print(fruit)

attempts = 0
while attempts < 3:                 # unknown count → while
    attempts += 1
````````````""",
"A": """`for` is **delivering mail down a street**: you stop after the last house. `while` is **knocking until someone answers**: you don't know how many tries it will take.""",
"R": """Known items or a known count → `for`. Unknown count, repeat until something changes → `while`.""",
"N": """🚫 **Common mistake:** forgetting to change the variable in a `while` loop, so it runs forever. (Press **Ctrl+C** to stop it.)"""}),

    dict(id="list_vs_dict", topic="list vs dictionary", module="M08", kind="compare",
         q="What is the difference between a list and a dictionary?",
         kw="list dictionary dict index key value",
         learn={
"L": """A **list** stores items in order and you look them up by **position** (`items[0]`). A **dictionary** stores **key → value** pairs and you look things up by **key** (`student["name"]`).""",
"E": """```python
scores = [88, 72, 95]
print(scores[0])               # 88  ← by position

student = {"name": "Alice", "age": 21}
print(student["name"])         # Alice  ← by key
```````````""",
"A": """A list is a **numbered queue**: position matters. A dictionary is a **phone book**: you look up a name, not a page number.""",
"R": """A plain sequence of similar things → list. Things that each need a name or label → dictionary.""",
"N": """🚫 **Common mistake:** using `student["phone"]` when the key might not exist. Use `student.get("phone", "N/A")` to avoid a `KeyError`."""}),

    dict(id="assign_vs_equals", topic="= vs ==", module="M03", kind="compare",
         q="What is the difference between = and ==?",
         kw="= == assignment comparison equal equals if",
         learn={
"L": """**`=`** *assigns* a value ("put 5 into x"). **`==`** *compares* two values ("is x equal to 5?") and gives `True` or `False`.""",
"E": """```python
x = 5          # assignment — stores 5 in x
print(x == 5)  # comparison — prints True
print(x == 9)  # prints False

if x == 5:     # ✓ use == inside an if
    print("five!")
``````````""",
"A": """`=` is **writing a name on a box and putting something inside**. `==` is **asking "are these two boxes holding the same thing?"**""",
"R": """Use `==` in `if` and `while` conditions. Use `=` only to store a value.""",
"N": """🚫 **Common mistake:** writing `if x = 5:` — that's a `SyntaxError`. You almost always want `if x == 5:`."""}),

    dict(id="print_vs_return", topic="print vs return", module="M06", kind="compare",
         q="What is the difference between print and return?",
         kw="print return function output value none",
         learn={
"L": """**`print()`** *shows* something on the screen for a human to read — then the value is gone. **`return`** *hands a value back* to the code that called the function, so it can be used again.""",
"E": """```python
def add_print(a, b):
    print(a + b)       # shows 7, but gives back None

def add_return(a, b):
    return a + b       # gives back 7

x = add_print(3, 4)    # prints 7, but x is None
y = add_return(3, 4)   # y is 7
print(y * 2)           # 14 ← we can keep using it
`````````""",
"A": """`print` is **reading a number out loud**: everyone hears it, but nobody can use it afterwards. `return` is **handing someone the number written on a card**: they can keep it and use it.""",
"R": """Functions that *calculate* something should `return` it. Use `print` only to display results.""",
"N": """🚫 **Common mistake:** printing inside a function and then expecting a value back — you get `None`."""}),

    dict(id="param_vs_arg", topic="parameter vs argument", module="M15", kind="compare",
         q="What is the difference between a parameter and an argument?",
         kw="parameter argument function call def",
         learn={
"L": """A **parameter** is the *name* in the function definition (`def greet(name):` → `name`). An **argument** is the *actual value* you pass when you call it (`greet("Alice")` → `"Alice"`).""",
"E": """```python
def greet(name):       # name    = parameter
    return f"Hi, {name}!"

greet("Alice")         # "Alice" = argument
````````""",
"A": """Parameters are the **blanks on a form**. Arguments are what you **write in the blanks**.""",
"R": """Parameters belong to the `def` line; arguments belong to the call. A parameter with no default must always get an argument.""",
"N": """🚫 **Common mistake:** calling `greet()` with nothing inside the brackets when `name` is required — `TypeError: missing 1 required positional argument`."""}),

    dict(id="break_vs_continue", topic="break vs continue", module="M05", kind="compare",
         q="What is the difference between break and continue?",
         kw="break continue loop skip exit stop",
         learn={
"L": """**`break`** *exits the whole loop* immediately. **`continue`** *skips the rest of this round* and jumps to the next one.""",
"E": """```python
for n in range(1, 6):
    if n == 3:
        continue       # skip 3 only
    print(n)           # 1 2 4 5

for n in range(1, 6):
    if n == 3:
        break          # stop everything at 3
    print(n)           # 1 2
```````""",
"A": """`continue` is **skipping one song** in a playlist. `break` is **turning the music off**.""",
"R": """`continue` → go to the next round of the same loop. `break` → leave the loop completely.""",
"N": """🚫 **Common mistake:** using `continue` in a `while` loop *before* updating the counter. The loop never moves on and runs forever."""}),

    dict(id="common_errors", topic="Common Python error messages", module="M09", kind="faq",
         q="What do common Python error messages mean?",
         kw="nameerror typeerror valueerror keyerror indexerror indentationerror syntaxerror zerodivisionerror error message",
         learn={
"L": """Python reports problems as **named errors**. The name tells you *what kind* of problem it is, and the line number tells you *where* it happened.""",
"E": """| Error | Plain English | Example |
|---|---|---|
| `SyntaxError` | Python can't read your code (missing `:`, bracket…) | `if x > 0` |
| `IndentationError` | Wrong spacing at the start of a line | body not indented |
| `NameError` | You used a name Python doesn't know | typo, or used before defining |
| `TypeError` | Wrong kind of value for the operation | `"5" + 1` |
| `ValueError` | Right type, but unusable value | `int("abc")` |
| `KeyError` | Dictionary key doesn't exist | `d["missing"]` |
| `IndexError` | List position doesn't exist | `[1, 2][5]` |
| `ZeroDivisionError` | Divided by zero | `10 / 0` |""",
"A": """An error message is like a **warning light on a car dashboard**: it doesn't fix anything, but it tells you which part to check.""",
"R": """Read the **last line** of the error first (it names the problem), then the line number just above it.""",
"N": """🚫 **Common mistake:** panicking at the long traceback. Ignore most of it — the last line and the line number are what matter."""}),

    dict(id="input_string", topic="input() always returns a string", module="M01", kind="faq",
         q="Why does input() give me a string and how do I get a number?",
         kw="input string convert int float number user type",
         learn={
"L": """`input()` always returns **text** (a string), even when the user types a number. To do math, convert it with `int()` or `float()`.""",
"E": """```python
age = input("Age? ")              # user types 21 → age is "21" (a string)
next_year = int(age) + 1          # ✓ int() converts it → 22

price = float(input("Price? "))   # float() for decimals
``````""",
"A": """`input()` is like a **handwritten note**: even if it says `21`, it's ink on paper, not a number you can add up until you read it *as* a number.""",
"R": """Always convert: `int(input(...))` for whole numbers, `float(input(...))` for decimals.""",
"N": """🚫 **Common mistake:** `age + 1` while `age` is still text → `TypeError`. And `int("abc")` raises a `ValueError`, so wrap user input in `try/except`."""}),

    dict(id="global_local", topic="local and global variables", module="M13", kind="faq",
         q="What are global and local variables?",
         kw="global local variable scope function inside outside",
         learn={
"L": """A **global variable** is created *outside* every function, so any function can read it. A **local variable** is created *inside* a function — it only exists there and disappears when the function ends.""",
"E": """```python
count = 10            # global — visible everywhere

def show():
    message = "hi"    # local — only exists inside show()
    print(count)      # ✓ can read the global
    print(message)    # ✓ can use its own local

show()
print(count)          # ✓ 10
print(message)        # ✗ NameError — message only lived inside show()

total = 0
def add_one():
    global total      # needed to CHANGE a global
    total += 1
`````""",
"A": """Scope is like **office floors**: a local variable lives only on its own floor (the function). Everyone can see the lobby (globals), but nobody outside can see into your private office.""",
"R": """A function can **read** a global, but to **change** one it must say `global name` first. Better still: pass values in as parameters and `return` results.""",
"N": """🚫 **Common mistake:** creating `message` inside a function and printing it outside — `NameError`, because it only lived inside the function."""}),

    dict(id="self_meaning", topic="self in classes", module="M11", kind="faq",
         q="What does self mean in a class?",
         kw="self init method class object attribute this",
         learn={
"L": """`self` is **the object a method is working on** — "this particular one". Python passes it in automatically, so you write it in the method definition but never when you call the method.""",
"E": """```python
class Dog:
    def __init__(self, name):
        self.name = name          # store the name on THIS dog

    def speak(self):
        return f"{self.name} says Woof!"

rex = Dog("Rex")
print(rex.speak())                # Rex says Woof!  (Python passed rex as self)
````""",
"A": """`self` is like writing **"my"** on your own mug: `self.name` means "*my* name", not anyone else's.""",
"R": """Every method in a class starts with `self`, and attributes are saved with `self.name = ...`.""",
"N": """🚫 **Common mistake:** writing `name = name` in `__init__` instead of `self.name = name` — the value is thrown away when the method ends."""}),

    dict(id="none_meaning", topic="None", module="M06", kind="faq",
         q="What is None in Python?",
         kw="none null nothing return value empty",
         learn={
"L": """`None` is Python's way of saying **"nothing here yet"**. It is a real value, not an error — and it's what a function gives back when it has no `return`.""",
"E": """```python
def say_hi():
    print("hi")        # no return statement

result = say_hi()      # prints hi
print(result)          # None

name = None            # "no value yet"
if name is None:
    print("name is not set")
```""",
"A": """`None` is an **empty parking space**: the space exists, there's just no car in it yet.""",
"R": """Check for it with `is None` (not `== None`).""",
"N": """🚫 **Common mistake:** forgetting `return` in a function, then being surprised the result is `None`."""}),
]
