from enum import Enum, auto

NUMBERS: set[str] = set("0123456789")
OPERATORS: set[str] = set("+-*/^=<>")
OPERATORS_BIG: set[str] = set([">=", "<="])
PARENTHESES: set[str] = set("()")


class TType(Enum):
    # Values
    NUM = auto()
    # Operators
    PLUS = auto()
    MINUS = auto()
    MUL = auto()
    DIV = auto()
    POW = auto()
    # Comparison
    GT = auto()
    LT = auto()
    GTE = auto()
    LTE = auto()
    # Parentheses
    LPAREN = auto()
    RPAREN = auto()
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
            case _:
                raise ValueError(f"Unknown operator: {curr_char}")

        return T(op, self.consume())

    def tokenize(self) -> list[T]:
        """Tokenizes the expression into a list of tokens."""
        num_int: str = ""

        while curr_char := self.curr():
            # print(f"Current char: {curr_char}, Position: {self.pos}")
            if curr_char in NUMBERS:
                self.tokens.append(self.lex_number())
                continue
            elif curr_char in OPERATORS:
                self.tokens.append(self.lex_operator())
                continue
            elif curr_char in PARENTHESES:
                self.tokens.append(
                    T(
                        TType.LPAREN if curr_char == "(" else TType.RPAREN,
                        self.consume(),
                    )
                )
                continue

            self.advance()

        if num_int:
            self.tokens.append(T(TType.NUM, num_int))

        self.tokens.append(T(TType.END, ""))

        return self.tokens
