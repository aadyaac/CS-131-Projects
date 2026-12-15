# Brewin Interpreter

An interpreter, written in Python, for **Brewin**, a small Lisp-like language with prefix syntax, built in four stages for UCLA CS 131 (Programming Languages), Fall 2026. Each stage extends the language: from arithmetic and variables, to functions and scoping, to closures and lists, to list comprehensions and exceptions.

```lisp
[func make_adder [x] [lambda [y] [+ x y]]]

[func main []
  [seq [[add10 [make_adder 10]]]
    [try
      [seq []
        [print [comp [add10 n] [for n in {1 2 3 4}] [when [> n 2]]]]
        [throw "done"]]
      [catch "done" [print "caught done"]]]]]
```
```
{13 14}
caught done
```

## What each version adds

| Version | File | Features |
|---|---|---|
| **v1** | `interpreterv1.py` | Integer and string values, variables in `seq` blocks, arithmetic (`+ - * /`), `print` and `inputi`, type and name error checking |
| **v2** | `interpreterv2.py` | User-defined functions with parameters and return values, booleans, `if`, `not`, comparison operators, string concatenation, `inputs`, nested lexical scopes with shadowing |
| **v3** | `interpreterv3.py` | First-class functions, lambdas with closures (captured variables outlive the function that made them), overloading by number of arguments, lists with `car`, `cdr`, `cons`, `append` and `length` |
| **v4** | `interpreterv4.py` | List comprehensions with multiple generators and `when` guards, exceptions with `throw`, nested `try`/`catch`, and division by zero raised as a catchable exception |

Each interpreter walks the abstract syntax tree (AST) produced by the course's parser. Later versions add an environment model for scoping, closure objects that capture their defining environment, and Python exceptions to unwind through nested calls for `throw`.

## Running it

Requires Python 3.11 or newer.

Run a Brewin program with a given version (here v4):
```bash
python3 -c "from interpreterv4 import Interpreter; Interpreter().run(open('program.br').read())"
```

Run a version's test suite (programs in `vN/tests` must produce the expected output, and programs in `vN/fails` must raise the expected error):
```bash
python3 tester.py 4
```

All public tests pass:

| Version | Tests passed |
|---|---|
| v1 | 13 / 13 |
| v2 | 17 / 17 |
| v3 | 21 / 21 |
| v4 | 19 / 19 |

## Project layout

| Path | Description |
|---|---|
| `interpreterv1.py` … `interpreterv4.py` | **My interpreters, one per project** |
| `v1/` … `v4/` | Test programs: `tests/` with expected output, `fails/` with expected errors |
| `p1spec/` … `p4spec/` | Language specification for each project |
| `brewlex.py`, `brewparse.py`, `element.py`, `intbase.py`, `ply/` | Lexer, parser, AST and interpreter base class, provided by the course |
| `tester.py`, `harness.py` | Test runner, provided by the course |

## Attribution

The parser, framework, test runner, tests and specifications were written by [Carey Nachenberg](http://careynachenberg.weebly.com/) and the CS 131 teaching assistants, and are not covered by any open-source license. The interpreters (`interpreterv1.py` to `interpreterv4.py`) are my own work.
