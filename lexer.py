from enum import Enum, auto

NUMBERS: set[str] = set("0123456789")
OPERATORS: set[str] = set("+-*/^=<>")
OPERATORS_BIG: set[str] = set([">=", "<="])
PARENTHESES: set[str] = set("()")
LETTERS: set[str] = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_")
STD_CONSTANTS: set[str] = {"pi", "e", "tau"}
STD_FUNCTIONS: set[str] = {
    # Trigonometric
    "sin",
    "cos",
    "tan",
    "cot",
    "sec",
    "csc",
    # Inverse Trigonometric
    "asin",
    "acos",
    "atan",
    "acot",
    "asec",
    "acsc",
    "arcsin",
    "arccos",
    "arctan",
    "arccot",
    "arcsec",
    "arccsc",
    # Hyperbolic
    "sinh",
    "cosh",
    "tanh",
    "coth",
    "sech",
    "csch",
    # Inverse Hyperbolic
    "asinh",
    "acosh",
    "atanh",
    "acoth",
    "asech",
    "acsch",
    "arcsinh",
    "arccosh",
    "arctanh",
    "arccoth",
    "arcsech",
    "arccsch",
    # Exponential & Logarithmic
    "exp",
    "log",
    "ln",
    # Powers & Roots
    "sqrt",
    "cbrt",
    # Rounding & Misc
    "abs",
    "floor",
    "ceil",
    "round",
    "trunc",
    "sign",
    "sgn",
    # Aggregation & Special
    "min",
    "max",
    "sum",
    "prod",
    "factorial",
    "fact",
    "gamma",
}
STD_IDENTIFIERS: set[str] = STD_CONSTANTS.union(STD_FUNCTIONS)


class TType(Enum):
    # Values
    NUM = auto()
    # Identifiers
    IDENT = auto()
    # Arithemetic
    PLUS = auto()
    MINUS = auto()
    MUL = auto()
    DIV = auto()
    POW = auto()
    # Assignment
    EQ = auto()
    # Comparison
    GT = auto()
    LT = auto()
    GTE = auto()
    LTE = auto()
    # Parentheses
    LPAREN = auto()
    RPAREN = auto()
    # Delimiters
    COMMA = auto()
    # Misc
    END = auto()


class T:
    def __init__(self, type_: TType, value: str) -> None:
        self.type: TType = type_
        self.value: str = value

    def __repr__(self) -> str:
        return f"T-{self.type.name}({self.value})"


class Lexer:
    def __init__(self, expr: str) -> None:
        if not expr:
            raise ValueError("Expression cannot be empty.")

        self.expr: str = expr
        self.pos: int = 0
        self.tokens: list[T] = []

    def curr(self) -> str:
        """Returns the current character in the expression."""
        if self.pos >= len(self.expr):
            return ""
        return self.expr[self.pos]

    def next(self) -> str:
        """Returns the next character in the expression."""
        if self.pos + 1 >= len(self.expr):
            return ""
        return self.expr[self.pos + 1]

    def advance(self) -> None:
        """Advances the position in the expression by one character."""
        self.pos += 1

    def consume(self) -> str:
        """Consumes the current character and returns it."""
        curr_char = self.curr()
        self.advance()
        return curr_char

    def lex_number(self) -> T:
        """Lexes an integer from the expression."""
        num_int: str = ""

        while curr_char := self.curr():
            if curr_char in NUMBERS:
                num_int += self.consume()
            else:
                break

        return T(TType.NUM, num_int)

    def lex_operator(self) -> T:
        """Lexes an operator from the expression."""
        curr_char = self.curr()
        next_char = self.next()
        op: TType

        if curr_char + next_char in OPERATORS_BIG:
            match curr_char + next_char:
                case ">=":
                    op = TType.GTE
                case "<=":
                    op = TType.LTE
                case _:
                    raise ValueError(f"Unknown operator: {curr_char + next_char}")
            return T(op, self.consume() + self.consume())

        match curr_char:
            case "+":
                op = TType.PLUS
            case "-":
                op = TType.MINUS
            case "*":
                op = TType.MUL
            case "/":
                op = TType.DIV
            case "^":
                op = TType.POW
            case "=":
                op = TType.EQ
            case ">":
                op = TType.GT
            case "<":
                op = TType.LT
            case _:
                raise ValueError(f"Unknown operator: {curr_char}")

        return T(op, self.consume())

    def lex_identifier(self) -> list[T]:
        """Lexes an identifier (variable or function name) from the expression."""
        identifier: str = ""
        while curr_char := self.curr():
            if curr_char in LETTERS:
                identifier += self.consume()
            else:
                break

        tokens: list[T] = []
        while len(identifier) > 1:
            if identifier in STD_IDENTIFIERS:
                tokens.append(T(TType.IDENT, identifier))
                return tokens

            tokens.append(T(TType.IDENT, identifier[0]))
            identifier = identifier[1:]

        tokens.append(T(TType.IDENT, identifier))
        return tokens

    def tokenize(self) -> list[T]:
        """Tokenizes the expression into a list of tokens."""
        num_int: str = ""

        while curr_char := self.curr():
            if curr_char.isspace():
                self.advance()
                continue

            if curr_char in NUMBERS:
                self.tokens.append(self.lex_number())
                continue

            if curr_char in OPERATORS:
                self.tokens.append(self.lex_operator())
                continue

            if curr_char in PARENTHESES:
                self.tokens.append(
                    T(
                        TType.LPAREN if curr_char == "(" else TType.RPAREN,
                        self.consume(),
                    )
                )
                continue

            if curr_char == ",":
                self.tokens.append(T(TType.COMMA, self.consume()))
                continue

            if curr_char in LETTERS:
                self.tokens.extend(self.lex_identifier())
                continue

            raise SyntaxError(f"Unexpected character: {curr_char}")

        if num_int:
            self.tokens.append(T(TType.NUM, num_int))

        self.tokens.append(T(TType.END, ""))

        return self.tokens
