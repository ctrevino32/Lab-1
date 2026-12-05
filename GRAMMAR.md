# Surge Grammar (EBNF)

Surge is a small language where **newlines end statements** and **curly braces
mark blocks**. Indentation does not matter, so the lexer does not emit
INDENT/DEDENT tokens.

Notation: `=` defines a rule, `|` means "or", `{ x }` means zero or more `x`,
`[ x ]` means optional `x`, `( )` groups, `"..."` is literal text, and
`(* ... *)` is a comment.

---

## Part 1: Lexical rules (Lab 1)

### Characters

```ebnf
digit         = "0" | "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9" ;
nonzero_digit = "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9" ;
letter        = "a" | ... | "z" | "A" | ... | "Z" ;
```

### Integers

```ebnf
INT = "0" | nonzero_digit { digit } ;
```

- Integers are one or more decimal digits. Leading zeros aren't allowed, so `007` is an error.
- A sign isn't part of an INT. `-5` is two tokens: `MINUS -` and `INT 5`.

### Floats

```ebnf
FLOAT    = INT "." digit { digit } [ exponent ]
         | INT exponent ;
exponent = ( "e" | "E" ) [ "+" | "-" ] digit { digit } ;
```

- Valid: `3.14`, `0.5`, `10.25`, `1e-3`, `2.5E10`, `6e2`.
- There must be at least one digit on **both** sides of the `.`, so `1.` and `.5` are errors.
- The whole part follows the INT rule, so `05.5` is an error (leading zero).
- `1.2.3` lexes as `FLOAT 1.2`, then errors on the second `.`.
- An `e` must be followed by digits, so `1e` and `1e+` are errors.
- Like INT, a sign isn't part of a FLOAT. The `+`/`-` inside an exponent is part of the FLOAT.

### Strings

```ebnf
STRING      = '"' { string_char | escape } '"' ;
string_char = (* any character except '"', '\' or a newline *) ;
escape      = "\" ( "n" | "t" | '"' | "\" ) ;
```

- Strings use double quotes only.
- Allowed escapes: `\n` (newline), `\t` (tab), `\"` (quote), `\\` (backslash).
- The lexeme is the exact source text, **including the quotes** and the escapes as written. For example, `"hi\n"` prints as `STRING "hi\n"`.
- Errors: a string that reaches a newline or the end of the file before its closing `"` (unclosed string), and any other escape such as `\q` (unknown escape).

### Identifiers and reserved words

```ebnf
ID      = ( letter | "_" ) { letter | digit | "_" } ;   (* but not a keyword *)
keyword = "let" | "fun" | "if" | "else" | "while"
        | "return" | "print" | "true" | "false" ;
```

- The lexer reads the longest word that fits the ID rule, then checks the keyword table. A keyword gets its own label, never ID.
- So `if` is `IF if`, but `iffy`, `if2` and `_if` are IDs.
- Keywords are case-sensitive: `If` and `PRINT` are IDs.

### Operators and punctuation

| Lexeme | Label | | Lexeme | Label |
|---|---|---|---|---|
| `+` | PLUS | | `==` | EQ |
| `-` | MINUS | | `!=` | NEQ |
| `*` | STAR | | `<` | LT |
| `/` | SLASH | | `<=` | LE |
| `%` | PERCENT | | `>` | GT |
| `=` | ASSIGN | | `>=` | GE |
| `!` | NOT | | `&&` | AND |
| `(` | LPAREN | | `\|\|` | OR |
| `)` | RPAREN | | `{` | LBRACE |
| `,` | COMMA | | `}` | RBRACE |

```ebnf
operator = "==" | "!=" | "<=" | ">=" | "&&" | "||"
         | "+" | "-" | "*" | "/" | "%" | "=" | "<" | ">" | "!"
         | "(" | ")" | "{" | "}" | "," ;
```

- **Longest match:** the lexer always tries the two-character operators first, so `==` is one `EQ` token, not two `ASSIGN` tokens, and `<=` is one `LE`.
- A single `&` or `|` is an error. Only `&&` and `||` exist.

### Newlines, whitespace and comments

```ebnf
NEWLINE    = "\n" ;
whitespace = " " | "\t" | "\r" ;                        (* skipped *)
comment    = "#" { (* any character except newline *) } ; (* skipped *)
```

- Spaces, tabs and carriage returns are skipped. They only separate tokens, so `x=2` and `x = 2` give the same tokens.
- A comment starts with `#` and runs to the end of the line. It's skipped, but the newline after it still produces a NEWLINE token.
- Every newline produces a NEWLINE token, because newlines end statements.

### Special tokens and errors

| Token | Lexeme printed |
|---|---|
| NEWLINE | `\n` (a backslash and an `n`, so the output stays one token per line) |
| EOF | empty, so it prints as `EOF ` |

On illegal input, the lexer prints `ERROR line L col C: message` to stderr and exits with code 1. Errors:

- unexpected character (for example `@`, `$`, `.` on its own, a single `&` or `|`)
- leading zero (`007`, `05.5`)
- bad float (`1.`, `1e`)
- unclosed string, unknown escape

---

## Part 2: Program shape (plan for Labs 2–4)

The parser will use these rules. They use the token labels from Part 1.

### Programs and statements

```ebnf
program   = { statement | NEWLINE } EOF ;
block     = "{" { statement | NEWLINE } "}" ;

statement = let_stmt | assign_stmt | print_stmt | return_stmt | expr_stmt
          | if_stmt | while_stmt | fun_decl ;

end         = NEWLINE | EOF ;
let_stmt    = "let" ID "=" expr end ;
assign_stmt = ID "=" expr end ;
print_stmt  = "print" expr end ;
return_stmt = "return" [ expr ] end ;
expr_stmt   = expr end ;

if_stmt    = "if" expr block [ "else" ( if_stmt | block ) ] ;
while_stmt = "while" expr block ;
fun_decl   = "fun" ID "(" [ params ] ")" block ;
params     = ID { "," ID } ;
```

- `let` declares a new variable. Plain `x = ...` changes one that already exists.
- Simple statements end at a newline (or the end of the file).
- Blocks use `{ }`. The opening `{` goes on the same line as `if`, `while` or `fun`, and `else` goes on the same line as the `}` before it.
- `assign_stmt` and `expr_stmt` can both start with an ID. The parser tells them apart by peeking at the next token: `=` means assignment.

### Expressions (lowest to highest precedence)

```ebnf
expr       = or_expr ;
or_expr    = and_expr   { "||" and_expr } ;
and_expr   = equality   { "&&" equality } ;
equality   = comparison { ( "==" | "!=" ) comparison } ;
comparison = term       { ( "<" | "<=" | ">" | ">=" ) term } ;
term       = factor     { ( "+" | "-" ) factor } ;
factor     = unary      { ( "*" | "/" | "%" ) unary } ;
unary      = ( "-" | "!" ) unary | call ;
call       = primary { "(" [ args ] ")" } ;
args       = expr { "," expr } ;
primary    = INT | FLOAT | STRING | "true" | "false" | ID | "(" expr ")" ;
```

- Each level is one nonterminal, so `*` binds tighter than `+`, and `+` binds tighter than `<`.
- The `{ }` loops make the binary operators **left-associative**: `10 - 3 - 2` is `(10 - 3) - 2`.
- Unary minus is how negative numbers are written: `-5` is `MINUS` applied to `INT 5`.

---

## Example program

```
# Surge example: factorial
fun fact(n) {
    if n <= 1 {
        return 1
    } else {
        return n * fact(n - 1)
    }
}

let rate = 2.5e-1
let name = "Surge"
print fact(5)
print name
```
