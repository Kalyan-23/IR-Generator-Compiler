<p align="center">
  <a href="#trace-an-expression"><img width="100%" src=".github/readme/cover.svg" alt="IR Generator · Trace an expression"></a>
</p>

<p align="center">
  <a href="#trace-an-expression">Trace an expression</a> &nbsp; · &nbsp; <a href="#run-locally">Run locally</a> &nbsp; · &nbsp; <a href="#source-tour">Source tour</a> &nbsp; · &nbsp; <a href="#screenshot">Screenshot</a>
</p>

**IR Generator** turns an arithmetic expression into tokens, a syntax tree, postfix notation and three-address code. Follow a single assignment through the Python implementation, then change one operator and see what it costs.

## Trace an expression

```text
x = (a + b) * (b + a)
```

There are three arithmetic operators on the page. How many arithmetic instructions will the generator emit?

<details>
<summary><strong>01 · Inspect the syntax tree</strong></summary>

The assignment puts the product into `x`. Multiplication has two addition nodes beneath it. Their operands appear in opposite orders.

| Node | Left | Right |
| --- | --- | --- |
| Product | `a + b` | `b + a` |
| First addition | `a` | `b` |
| Second addition | `b` | `a` |

The parser preserves both branches. Reuse happens later, during code generation.

</details>

<details>
<summary><strong>02 · Predict the postfix sequence</strong></summary>

```text
a b + b a + * x =
```

The converter visits operands before their operator. It emits the assignment target after the right-hand expression. Unary negation has its own `uminus` token.

</details>

<details>
<summary><strong>03 · Count the instructions</strong></summary>

**Two arithmetic instructions and one assignment.** The generator recognises `b + a` as the same calculation as `a + b`. It reuses `t1`.

```text
t1 = a + b
t2 = t1 * t1
x  = t2
```

In the interface, switch from quadruples to triples to see how a result can be referenced by instruction index. Indirect triples add a separate pointer table.

</details>

<details>
<summary><strong>Bonus · Replace both additions with subtraction</strong></summary>

```text
x = (a - b) * (b - a)
```

Now the generator needs three arithmetic instructions. Exchanging the operands of a subtraction changes the expression, so it computes `t1 = a - b` and `t2 = b - a` separately, then multiplies them.

</details>

## Compare optimisations

Select **Three Address Code** and build `result = (2 + 3) * x + (2 + 3) * x`. Switch off both options, then enable them one at a time. The unoptimised version emits six instructions including assignment. Folding and reuse together bring it down to three.

The [folding pass](optimizer.py) evaluates integer addition, subtraction, multiplication and negation. Division and decimal arithmetic stay explicit. The generator reserves source identifiers before allocating temporaries and invalidates expressions when an operand is reassigned. Download the JSON report to compare the original quadruples, optimised quadruples, triples and pointer table.

Run `python -m unittest` for the regression suite. The tests use only the Python standard library.

## Run locally

Use Python 3.11 or newer and start Streamlit from the project root. The filename starts with a capital **A**.

```sh
git clone https://github.com/Kalyan-23/IR-Generator-Compiler.git
cd IR-Generator-Compiler
python -m pip install -r requirements.txt
python -m streamlit run App.py
```

<details>
<summary><strong>Check the example from a Python console without Streamlit</strong></summary>

```python
from Parser import parse
from Postfix import to_postfix
from Codegen import generate_tac

statements, tokens = parse("x = (a + b) * (b + a)")
print(to_postfix(statements)[0])
for instruction in generate_tac(statements).records:
    print(instruction)
```

</details>

## Source tour

[Tokenise](Lexer.py) · [Parse](Parser.py) · [Draw the tree](ast_visual.py) · [Convert to postfix](Postfix.py) · [Generate code](Codegen.py) · [Open the UI source](App.py)

The toolkit covers identifiers, numbers, arithmetic, unary minus, parentheses and assignments. Branches, loops and machine-code generation are outside its current scope.

## Screenshot

![IR Generator — Streamlit interface 1](https://github.com/user-attachments/assets/38cc4c6f-8daa-489a-a08f-6d37208cc67a)

## Headless compiler and diagnostics

Use the compiler outside Streamlit for scripts and automated testing:

```bash
echo "x = (2 + 3) * 4; y = x + 1" | python compile_ir.py --fold-constants
python compile_ir.py example.txt --no-cse
python -m unittest -v
```

JSON output includes tokens, AST, postfix, quadruples, triples, indirect pointers,
and the emitted instruction count. Invalid source returns a nonzero exit code
with a diagnostic on stderr. Statements on the same line must use semicolons;
newlines, including Windows CRLF, can separate statements.
