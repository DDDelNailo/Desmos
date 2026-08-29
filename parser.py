from lexer import T, TType, STD_FUNCTIONS


class ASTNode:
    """Base class for all nodes in the abstract syntax tree (AST)."""

    pass


class NumNode(ASTNode):
    """Represents a numeric literal in the AST."""

    def __init__(self, value: str) -> None:
        self.value = value

    def __repr__(self) -> str:
        return f"NumNode({self.value})"


class UnaryOpNode(ASTNode):
    """Represents a unary operation (e.g., negation) in the AST."""

    def __init__(self, op: T, operand: ASTNode) -> None:
        self.op: T = op
        self.operand: ASTNode = operand

    def __repr__(self) -> str:
        return f"UnaryOpNode({self.op.value}, {self.operand})"


class BinOpNode(ASTNode):
    """Represents a binary operation (e.g., +, -, *, /) in the AST."""

    def __init__(self, left: ASTNode, op: T, right: ASTNode) -> None:
        self.left: ASTNode = left
        self.op: T = op
        self.right: ASTNode = right

    def __repr__(self) -> str:
        return f"BinOpNode({self.left}, {self.op.value}, {self.right})"


class VarNode(ASTNode):
    """Represents a variable in the AST."""

    def __init__(self, name: str) -> None:
        self.name: str = name

    def __repr__(self) -> str:
        return f"VarNode({self.name})"


class FuncNode(ASTNode):
    """Represents a function call in the AST."""

    def __init__(self, name: str, arg: ASTNode) -> None:
        self.name: str = name
        self.arg: ASTNode = arg

    def __repr__(self) -> str:
        return f"FuncNode({self.name}, {self.arg})"


class SiblingNode(ASTNode):
    """Represents two or more adjacent expressions."""

    def __init__(self, nodes: list[ASTNode]) -> None:
        self.nodes = nodes

    def __repr__(self) -> str:
        return f"SiblingNode({', '.join(map(str, self.nodes))})"


class ParenthesisNode(ASTNode):
    """Represents a parenthesized expression in the AST."""

    def __init__(self, expr: ASTNode) -> None:
        self.expr: ASTNode = expr

    def __repr__(self) -> str:
        return f"ParenthesisNode({self.expr})"


class AssignNode(ASTNode):
    """Represents an assignment operation in the AST."""

    def __init__(self, var_name: str, value: ASTNode) -> None:
        self.var_name: str = var_name
        self.value: ASTNode = value

    def __repr__(self) -> str:
        return f"AssignNode({self.var_name}, {self.value})"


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
        """Handles highest precedence: numbers, function calls, variables, and groups."""
        token: T = self.curr()

        if token.type == TType.NUM:
            self.consume()
            return NumNode(token.value)

        if token.type == TType.IDENT:
            name = self.consume().value
            if self.curr().type == TType.LPAREN:
                self.consume()
                arg = self.additive()

                if self.curr().type != TType.RPAREN:
                    raise SyntaxError("Missing closing parenthesis")

                self.consume()
                return FuncNode(name, arg)

            return VarNode(name)

        if token.type == TType.LPAREN:
            self.consume()
            node = self.additive()

            if self.curr().type != TType.RPAREN:
                raise SyntaxError("Missing closing parenthesis")

            self.consume()
            return ParenthesisNode(node)

        raise SyntaxError(f"Unexpected token in factor: {token}")

    def power(self) -> ASTNode:
        left = self.factor()

        if self.curr().type == TType.POW:
            op_token = self.consume()
            right = self.unary()

            if (
                isinstance(left, VarNode)
                and left.name in STD_FUNCTIONS
                and self.curr().type == TType.LPAREN
            ):
                self.consume()
                arg = self.additive()

                if self.curr().type != TType.RPAREN:
                    raise SyntaxError("Missing closing parenthesis")

                self.consume()
                return BinOpNode(FuncNode(left.name, arg), op_token, right)

            return BinOpNode(left, op_token, right)

        return left

    def unary(self) -> ASTNode:
        token = self.curr()

        if token.type == TType.MINUS:
            self.consume()
            return UnaryOpNode(token, self.unary())

        if token.type == TType.PLUS:
            self.consume()
            return self.unary()

        return self.power()

    def term(self) -> ASTNode:
        """Handles multiplication, division, and implicit multiplication."""
        left = self.unary()

        while True:
            if self.curr().type in (TType.MUL, TType.DIV):
                op = self.consume()
                right = self.unary()
                left = BinOpNode(left, op, right)

            elif self.curr().type in (
                TType.NUM,
                TType.IDENT,
                TType.LPAREN,
            ):
                nodes = [left]

                while self.curr().type in (
                    TType.NUM,
                    TType.IDENT,
                    TType.LPAREN,
                ):
                    nodes.append(self.unary())

                left = SiblingNode(nodes)
            else:
                break

        return left

    def additive(self) -> ASTNode:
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

    def expr(self) -> ASTNode:
        left = self.additive()

        if self.curr().type == TType.EQ:
            if not isinstance(left, VarNode):
                raise SyntaxError("Left side of assignment must be a variable")

            _ = self.consume()
            right = self.additive()

            if self.curr().type == TType.EQ:
                raise SyntaxError("Chained assignment is not allowed")

            return AssignNode(left.name, right)

        return left

    def parse(self) -> ASTNode:
        """Parses the tokens into an abstract syntax tree (AST)."""
        node = self.expr()

        if self.curr().type == TType.END:
            return node

        raise SyntaxError(f"Unexpected token at end: {self.curr()}")
