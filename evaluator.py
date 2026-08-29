import math
from typing import Any, Dict, Union, Callable

from lexer import T
from parser import (
    NumNode,
    BinOpNode,
    ParenthesisNode,
    UnaryOpNode,
    VarNode,
    AssignNode,
    SiblingNode,
)


class Evaluator:
    """Recursively evaluates an AST node into numerical values or callable functions."""

    def __init__(
        self, variables: Dict[str, Union[float, Callable[[float], float]]]
    ) -> None:
        self.env = variables
        self.env.update(
            {
                "pi": math.pi,
                "e": math.e,
                "sin": math.sin,
                "cos": math.cos,
                "tan": math.tan,
                "sqrt": math.sqrt,
                "abs": abs,
                "log": math.log10,
                "ln": math.log,
            }
        )

    def evaluate(self, node: Any) -> float:
        """Main dispatcher for AST evaluation."""
        if node is None:
            raise ValueError("Cannot evaluate empty node.")

        if isinstance(node, NumNode):
            return float(node.value)

        if isinstance(node, VarNode):
            var_name = node.name
            if var_name not in self.env:
                raise NameError(f"Undefined variable or constant: '{var_name}'")
            var = self.env[var_name]
            if not isinstance(var, (int, float)):
                raise TypeError(f"'{var_name}' is not a variable.")
            return var

        if isinstance(node, UnaryOpNode):
            val = self.evaluate(node.operand)
            return self._eval_unary_op(node.op, val)

        if isinstance(node, BinOpNode):
            left_val = self.evaluate(node.left)
            right_val = self.evaluate(node.right)
            return self._eval_binary_op(node.op, left_val, right_val)

        if isinstance(node, SiblingNode):
            result = 1.0
            i = 0

            while i < len(node.nodes):
                current_node = node.nodes[i]

                if (
                    isinstance(current_node, VarNode)
                    and i + 1 < len(node.nodes)
                    and isinstance(node.nodes[i + 1], ParenthesisNode)
                ):
                    var_name = current_node.name
                    var = self.env.get(var_name)

                    if var is not None and callable(var):
                        parenthesis = node.nodes[i + 1]
                        assert isinstance(parenthesis, ParenthesisNode)
                        arg_val = self.evaluate(parenthesis.expr)

                        result *= var(arg_val)
                        i += 2
                        continue

                result *= self.evaluate(current_node)
                i += 1

            return result

        if isinstance(node, ParenthesisNode):
            return self.evaluate(node.expr)

        if isinstance(node, AssignNode):
            var_name = node.var_name
            value = self.evaluate(node.value)
            self.env[var_name] = value
            return value

        raise TypeError(f"Unrecognized AST node structure: {type(node)} -> {node}")

    def _eval_unary_op(self, op: T, val: float) -> float:
        match op.value:
            case "-":
                return -val
            case _:
                raise ValueError(f"Unsupported unary operator: '{op}'")

    def _eval_binary_op(self, op: T, left: float, right: float) -> float:
        match op.value:
            case "+":
                return left + right
            case "-":
                return left - right
            case "*":
                return left * right
            case "/":
                if right == 0:
                    return float("nan")
                return left / right
            case "^":
                return left**right
            case _:
                raise ValueError(f"Unsupported binary operator: '{op}'")
