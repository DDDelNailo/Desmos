from lexer import Lexer, T, TType
from valid_exprs import valid_exprs

# from invalid_exprs import invalid_exprs


class ASTNode:
    """Base class for all nodes in the abstract syntax tree (AST)."""

    pass


class NumNode(ASTNode):
    """Represents a numeric literal in the AST."""

    def __init__(self, value: str) -> None:
        self.value = value

    def __repr__(self) -> str:
        return f"NumNode({self.value})"


class BinOpNode(ASTNode):
    """Represents a binary operation (e.g., +, -, *, /) in the AST."""

    def __init__(self, left: ASTNode, op: T, right: ASTNode) -> None:
        self.left = left
        self.op = op
        self.right = right

    def __repr__(self) -> str:
        return f"BinOpNode({self.left}, {self.op.value}, {self.right})"


class Parser:
    def __init__(self, tokens: list[T]) -> None:
        self.tokens = tokens
        self.pos = 0

    def curr(self) -> T:
        """Returns the current token without consuming it."""
        if self.pos >= len(self.tokens):
            return T(TType.END, "")
        return self.tokens[self.pos]

    def next(self) -> T:
        """Returns the next token without consuming it."""
        if self.pos + 1 >= len(self.tokens):
            return T(TType.END, "")
        return self.tokens[self.pos + 1]

    def advance(self) -> None:
        """Advances the position in the token list by one."""
        self.pos += 1

    def consume(self) -> T:
        """Consumes the current token and returns it."""
        token = self.curr()
        self.advance()
        return token

    def factor(self) -> ASTNode:
        """Handles highest precedence: numbers and groups."""
        token: T = self.curr()

        if token.type == TType.NUM:
            self.consume()
            return NumNode(token.value)

        elif token.type == TType.LPAREN:
            self.consume()
            node = self.expr()

            if self.curr().type != TType.RPAREN:
                raise SyntaxError("Missing closing parenthesis")

            self.consume()
            return node

        raise SyntaxError(f"Unexpected token in factor: {token}")

    def unary(self) -> ASTNode:
        """Handles unary operations (e.g., -5)."""
        token: T = self.curr()

        if token.type == TType.MINUS:
            self.consume()
            node = self.unary()
            return BinOpNode(NumNode("0"), token, node)

        return self.factor()

    def power(self) -> ASTNode:
        """Handles high precedence: exponentiation."""
        left = self.unary()

        while self.curr().type == TType.POW:
            op_token = self.consume()
            right = self.power()
            left = BinOpNode(left, op_token, right)

        return left

    def term(self) -> ASTNode:
        """Handles mid precedence: multiplication and division."""
        left = self.power()

        while self.curr().type in (TType.MUL, TType.DIV):
            op_token = self.consume()
            right = self.power()
            left = BinOpNode(left, op_token, right)

        return left

    def expr(self) -> ASTNode:
        """Handles lowest precedence: addition and subtraction."""
        left: ASTNode = self.term()

        while self.curr().type in (
            TType.PLUS,
            TType.MINUS,
        ):
            op_token = self.consume()
            right: ASTNode = self.term()
            left = BinOpNode(left, op_token, right)

        return left

    def parse(self) -> ASTNode:
        """Parses the tokens into an abstract syntax tree (AST)."""
        node = self.expr()

        if self.curr().type == TType.END:
            return node

        raise SyntaxError(f"Unexpected token at end: {self.curr()}")


if __name__ == "__main__":
    for expr in valid_exprs[:12]:
        print(f"Expr: {expr}")
        lexer = Lexer(expr)
        tokens = lexer.tokenize()
        print(f"Tokens: {tokens}")
        parser = Parser(tokens)
        ast = parser.parse()
        print(f"AST: {ast}")
        print()

    # expr = "1<=3>5<<2=5>=2"
    # print(f"Expr: {expr}")
    # lexer = Lexer(expr)
    # tokens = lexer.tokenize()
    # print(f"Tokens: {tokens}")

r"""
\sin \left(x^{2}\right) -> Sin(Exp(Var(x), Lit(2)))
f\left(x\right)=5 -> Eq(Mult(Var(f), Par(Var(x))), Lit(5))
y=\frac{d}{dx}\left(\frac{f\left(x\right)^{2}}{x_{1}}\right) -> Eq(Var(y), Mult(Div(Var(d), Mult(Var(d), Var(x)))), Div(Mult(Var(f), Exp(Par(Var(x)), Lit(2))), Subscript(Var(x), Lit(1))))
x_{n+1}=x_{n}+1 -> Eq(Subscript(Var(x), Add(Var(n) + Lit(1))), Subscript(Var(x), Var(n)) + Lit(1))
\left(5+t,\ t\right) -> Par(Add(Lit(5), Var(t)), Var(t))
x+y<5 -> LT(Add(Var(x), Var(y)), Lit(5)) 
\int_{0}^{x}t^{2}dt -> Integral(Lit(0), Var(x), Exp(Var(x), 2), Mult(Var(d), Var(t)))
2\cdot 3\cdot 4 -> Mult(Mult(Lit(2), Lit(3)), Lit(4))
"""


""""

| Precedence | Math Feature | Grammar Method | Behavior / Description |
|---|---|---|---|
| 1 (Lowest) | +, - | expr() | Evaluated last. Loops through linear additions. |
| 2 | *, / | term() | Evaluated next. Groups multiplication items. |
| 3 | ^ (Power) | power() (New) | Evaluated before standard multiplying. |
| 4 | Unary -, + | unary() (Optional) | Signs directly attached to a single number (e.g., -5). |
| 5 (Highest) | Numbers, () | factor() | Evaluated first. The atomic building blocks. |

* Functions (sin(), log(), sqrt()): Check these inside factor(). A function behaves exactly like a number or a parenthesis group—it wraps a value tightly.
* Unary Negative (-5): Create an intermediate unary() method between power() and factor(). It checks if the current token is a MINUS. If it is, it consumes it and calls itself, wrapping the result in a UnaryOpNode.

"""
