# Surge Lexer (Lab 1)

## Language name and summary

**Surge** is a small imperative language. Source files use the `.sg` extension.

- Newlines end statements, so the lexer emits a `NEWLINE` token for every line break.
- Blocks use curly braces `{ }`. Indentation doesn't matter, so there are no INDENT/DEDENT tokens.
- Types: integers, floats, strings and booleans (`true` / `false`).
- Keywords: `let`, `fun`, `if`, `else`, `while`, `return`, `print`, `true`, `false`.
- Comments start with `#` and run to the end of the line.

A short Surge program:

```
# factorial
fun fact(n) {
    if n <= 1 {
        return 1
    } else {
        return n * fact(n - 1)
    }
}

print fact(5)
```

This is Lab 1 of 4: Lexer → Parser → Evaluator → Interpreter.

## EBNF

The full grammar is in [GRAMMAR.md](GRAMMAR.md).

- **Part 1** is the lexical rules: how INT, FLOAT, STRING, ID, keywords, operators, NEWLINE and comments are formed.
- **Part 2** is the program, statement and expression structure planned for Labs 2–4.

## Environment

- Python 3.8 or newer, standard library only. Nothing to install.
- Works on Windows, macOS and Linux.
- On Windows, type `python` instead of `python3` if that's how Python is installed.
- `run_tests.sh` needs a Unix-style shell: macOS or Linux Terminal, Git Bash, or WSL on Windows.

## Run

Run the lexer on one file:

```
python3 lexer.py <file.sg>
```

Example:

```
python3 lexer.py tests/program.sg
```

Tokens are printed to stdout, one per line. If the input has an error, the lexer prints an error message to stderr and exits with code 1 (see [Output format](#output-format)).

## Test inputs

All test inputs are in `tests/`. The expected output for each one is in `tests/expected/<name>.out`. For the error tests, that file holds the error message.

Run every test and compare it to the expected output:

```
./run_tests.sh
```

This should print `15 passed, 0 failed`. To view a single test's output, run the lexer on that file, for example `python3 lexer.py tests/operators.sg`.

| File | What it proves |
|---|---|
| `ints_valid.sg` | `0`, `42` and `100` are INT tokens |
| `ints_leading_zero.sg` | `007` is an error (leading zeros aren't allowed) |
| `floats_valid.sg` | Decimal floats (`3.14`, `0.5`, `0.0`) and scientific floats (`1e-3`, `2.5E10`, `1E+4`) |
| `floats_trailing_dot.sg` | `1.` is an error (a digit is required after `.`) |
| `floats_bad_exponent.sg` | `1e` is an error (the exponent needs digits) |
| `floats_double_dot.sg` | `1.2.3` reads `1.2`, then errors on the second `.` |
| `strings_valid.sg` | Empty strings, plus every escape: `\t`, `\"`, `\\`, `\n` |
| `strings_unclosed.sg` | A string with no closing quote before the newline is an error |
| `strings_bad_escape.sg` | An unknown escape, `\q`, is an error |
| `keywords_vs_ids.sg` | Keywords get their own labels; look-alikes like `iffy`, `if2`, `_if`, `If`, `printer` and `True` are IDs |
| `operators.sg` | Every operator and punctuation token; longest match (`x==y` is `ID EQ ID`, `a<=b` is `ID LE ID`) |
| `comments_whitespace.sg` | Comments, spaces and tabs are skipped; blank lines still produce NEWLINE |
| `illegal_char.sg` | `@` is an unexpected character error |
| `illegal_single_amp.sg` | A single `&` is an error (only `&&` exists) |
| `program.sg` | A short real program that uses every token category |

## Output format

Each token is printed on its own line as `LABEL lexeme`: the label, one space, then the exact source text.

```
LET let
ID x
ASSIGN =
INT 2
NEWLINE \n
EOF 
```

| Labels | Meaning |
|---|---|
| `INT`, `FLOAT`, `STRING`, `ID` | Literals and names |
| `LET`, `FUN`, `IF`, `ELSE`, `WHILE`, `RETURN`, `PRINT`, `TRUE`, `FALSE` | Keywords |
| `PLUS`, `MINUS`, `STAR`, `SLASH`, `PERCENT`, `ASSIGN`, `EQ`, `NEQ`, `LT`, `LE`, `GT`, `GE`, `AND`, `OR`, `NOT` | Operators |
| `LPAREN`, `RPAREN`, `LBRACE`, `RBRACE`, `COMMA` | Punctuation |
| `NEWLINE`, `EOF` | Structure |

Notes:

- **STRING** lexemes include the quotes, and escapes are printed exactly as they're written in the source: `STRING "say \"hi\""`.
- **NEWLINE** prints the two characters `\n` as its lexeme, so the output stays one token per line.
- **EOF** has an empty lexeme, so it prints as `EOF` followed by a space.
- **Errors** go to stderr as `ERROR line L col C: message`, and the program exits with code 1. For example, `ERROR line 1 col 1: no leading zeros`.

## AI / assistance

<!-- Fill this in yourself, in your own words. The spec counts false statements here as an academic honesty issue. Cover these three points: -->

- **Did I use AI tools?** Yes, I used Claude 
- **What I used them for:** I used Claude for debugging and coming up with tests to check the code.
- **Understanding:** I can understand everything written. 
