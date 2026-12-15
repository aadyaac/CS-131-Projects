# Brewin Interpreter

An interpreter, written in Python, for **Brewin**, a small Lisp-like language with prefix syntax. Built for UCLA CS 131 (Programming Languages), Fall 2026, Project 1.

```lisp
[func main []
  [seq [[x 5] [y [* x 3]]]
    [print "x times 3 is " y]]]
```
```
x times 3 is 15
```

## What I implemented

`interpreterv1.py` takes the abstract syntax tree (AST) produced by the course's parser and evaluates it:

- **Program checks**: the program must define exactly one function, named `main`, with no parameters.
- **Expressions**: integer and string literals, variable references, and nested function calls, evaluated recursively.
- **Variables**: `seq` blocks define variables in order (each can use the ones before it), then evaluate a list of expressions and return the last result. Redefining a variable is an error.
- **Built-in functions**:
  - `print` concatenates and prints its arguments
  - `inputi` prints an optional prompt and reads an integer from input
- **Arithmetic**: `+`, `-`, `*`, `/` (integer division), with type checking.
- **Error handling**: reports name errors (undefined variables or functions, wrong argument counts, missing `main`) and type errors (arithmetic on strings) as the spec requires.

## Running it

Requires Python 3.11 or newer.

Run a Brewin program:
```bash
python3 -c "from interpreterv1 import Interpreter; Interpreter().run(open('program.br').read())"
```

Run the test suite (programs in `v1/tests` must produce the expected output, programs in `v1/fails` must raise the expected error):
```bash
python3 tester.py 1
```
All 13 public tests pass.

## Project layout

| File | Description |
|---|---|
| `interpreterv1.py` | **My interpreter** |
| `v1/tests`, `v1/fails` | Test programs with expected output or errors |
| `p1spec/` | The project specification |
| `brewlex.py`, `brewparse.py`, `element.py`, `intbase.py`, `ply/` | Lexer, parser, AST and interpreter base class, provided by the course |
| `tester.py`, `harness.py` | Test runner, provided by the course |

## Attribution

The parser, framework, test runner and specification were written by [Carey Nachenberg](http://careynachenberg.weebly.com/) and the CS 131 teaching assistants, and are not covered by any open-source license. `interpreterv1.py` is my own work.
