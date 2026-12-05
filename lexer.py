import sys

# Every token has a label (its kind) and a lexeme (the exact source text).
class Token:
    def __init__(self, label, lexeme, line, col):
        self.label = label
        self.lexeme = lexeme
        self.line = line
        self.col = col

# Reserved words map to their own labels, so they are never emitted as ID.
KEYWORDS = {
    "let": "LET", "fun": "FUN", "if": "IF", "else": "ELSE",
    "while": "WHILE", "return": "RETURN", "print": "PRINT",
    "true": "TRUE", "false": "FALSE",
}

# Two-character operators are checked first (longest match), so "==" is EQ, not ASSIGN ASSIGN.
TWO_CHAR_OPS = {
    "==": "EQ", "!=": "NEQ", "<=": "LE", ">=": "GE",
    "&&": "AND", "||": "OR",
}

ONE_CHAR_OPS = {
    "+": "PLUS", "-": "MINUS", "*": "STAR", "/": "SLASH", "%": "PERCENT",
    "=": "ASSIGN", "<": "LT", ">": "GT", "!": "NOT",
    "(": "LPAREN", ")": "RPAREN", "{": "LBRACE", "}": "RBRACE", ",": "COMMA",
}

DIGITS = "0123456789"
LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
ESCAPES = 'nt"\\'    # the characters allowed after a backslash in a string

# These helpers check for "" first, because in Python '' in "abc" is True.
def is_digit(ch):
    return ch != "" and ch in DIGITS

def is_id_start(ch):
    return ch != "" and (ch in LETTERS or ch == "_")

def is_id_char(ch):
    return is_id_start(ch) or is_digit(ch)

class LexError(Exception):
    pass

class Lexer:
    def __init__(self, src):
        self.src = src
        self.pos = 0      # index of the current character
        self.line = 1
        self.col = 1

    def peek(self, offset=0):
        """Look at a character without consuming it ('' means end of input)."""
        i = self.pos + offset
        return self.src[i] if i < len(self.src) else ""

    def advance(self):
        """Consume one character and keep line/col up to date."""
        ch = self.src[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def error(self, msg, line=None, col=None):
        """Report an error at (line, col), or at the current position if none is given."""
        if line is None:
            line, col = self.line, self.col
        raise LexError(f"line {line} col {col}: {msg}")

    def skip_digits(self):
        """{ digit } : consume zero or more digits."""
        while is_digit(self.peek()):
            self.advance()

    def lex_number(self, line, col):
        """INT   = "0" | nonzero_digit { digit } ;
           FLOAT = INT "." digit { digit } [ exponent ] | INT exponent ;"""
        start = self.pos
        label = "INT"

        # Whole part, which follows the INT rule.
        self.skip_digits()
        whole = self.src[start:self.pos]
        if whole.startswith("0") and len(whole) > 1:
            self.error("no leading zeros", line, col)

        # Optional fraction: "." must be followed by at least one digit.
        if self.peek() == ".":
            self.advance()
            if not is_digit(self.peek()):
                self.error("expected a digit after '.'")
            self.skip_digits()
            label = "FLOAT"

        # Optional exponent: e or E, an optional sign, then at least one digit.
        if self.peek() in ("e", "E"):
            self.advance()
            if self.peek() in ("+", "-"):
                self.advance()
            if not is_digit(self.peek()):
                self.error("expected a digit in the exponent")
            self.skip_digits()
            label = "FLOAT"

        return Token(label, self.src[start:self.pos], line, col)

    def lex_word(self, line, col):
        """ID = ( letter | "_" ) { letter | digit | "_" } ;  then check the keyword table."""
        start = self.pos
        while is_id_char(self.peek()):
            self.advance()
        text = self.src[start:self.pos]
        label = KEYWORDS.get(text, "ID")   # a keyword gets its own label, anything else is ID
        return Token(label, text, line, col)

    def lex_string(self, line, col):
        """STRING = '"' { string_char | escape } '"' ;  the lexeme keeps the quotes and escapes."""
        start = self.pos
        self.advance()                       # opening quote
        while True:
            ch = self.peek()
            if ch == "" or ch == "\n":       # hit end of line or file before the closing quote
                self.error("unclosed string", line, col)
            if ch == '"':                    # closing quote
                self.advance()
                break
            if ch == "\\":                   # escape: backslash plus one allowed character
                self.advance()
                esc = self.peek()
                if esc == "" or esc == "\n":
                    self.error("unclosed string", line, col)
                if esc not in ESCAPES:
                    self.error(f"unknown escape '\\{esc}'")
                self.advance()
            else:                            # any other character is part of the string
                self.advance()
        return Token("STRING", self.src[start:self.pos], line, col)

    def skip_comment(self):
        """comment = "#" { any character except newline } ;  the newline itself is kept."""
        while self.peek() != "" and self.peek() != "\n":
            self.advance()

    def tokens(self):
        result = []
        while self.peek() != "":
            ch = self.peek()
            line, col = self.line, self.col   # where this token starts
            two = ch + self.peek(1)           # the next two characters, for longest match

            if ch in " \t\r":                 # skip spaces and tabs
                self.advance()
            elif ch == "\n":                  # newlines end statements in Surge
                self.advance()
                result.append(Token("NEWLINE", "\\n", line, col))
            elif ch == "#":                   # comment runs to end of line
                self.skip_comment()
            elif is_digit(ch):                # INT or FLOAT starts with a digit
                result.append(self.lex_number(line, col))
            elif is_id_start(ch):             # ID or keyword starts with a letter or _
                result.append(self.lex_word(line, col))
            elif ch == '"':                   # string literal
                result.append(self.lex_string(line, col))
            elif two in TWO_CHAR_OPS:         # try two-character operators first
                self.advance()
                self.advance()
                result.append(Token(TWO_CHAR_OPS[two], two, line, col))
            elif ch in ONE_CHAR_OPS:          # then one-character operators
                self.advance()
                result.append(Token(ONE_CHAR_OPS[ch], ch, line, col))
            else:
                self.error(f"unexpected character {ch!r}")

        result.append(Token("EOF", "", self.line, self.col))
        return result

def main():
    if len(sys.argv) != 2:
        print("usage: python3 lexer.py <file.sg>", file=sys.stderr)
        sys.exit(2)
    with open(sys.argv[1], encoding="utf-8") as f:
        src = f.read()
    try:
        for tok in Lexer(src).tokens():
            print(f"{tok.label} {tok.lexeme}")
    except LexError as e:
        print(f"ERROR {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
