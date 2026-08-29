import math
from typing import Any, cast

from lexer import T
from parser import (
    NumNode,
    BinOpNode,
    ParenthesisNode,
    UnaryOpNode,
    VarNode,
    FuncNode,
    AssignNode,
    SiblingNode,
)


class Evaluator:
    """Recursively evaluates an AST node into numerical values or callable functions."""

    def __init__(self, variables: dict[str, Any]) -> None:
        self.env: dict[str, Any] = variables
        self.env.update(
            {
                "pi": math.pi,
                "e": math.e,
                "tau": math.tau,
                # Trigonometric
                "sin": math.sin,
                "cos": math.cos,
                "tan": math.tan,
                "cot": lambda x: 1 / math.tan(x),
                "sec": lambda x: 1 / math.cos(x),
                "csc": lambda x: 1 / math.sin(x),
                # Inverse Trigonometric
                "asin": math.asin,
                "acos": math.acos,
                "atan": math.atan,
                "acot": lambda x: math.atan(1 / x),
                "asec": lambda x: math.acos(1 / x),
                "acsc": lambda x: math.asin(1 / x),
                "arcsin": math.asin,
                "arccos": math.acos,
                "arctan": math.atan,
                "arccot": lambda x: math.atan(1 / x),
                "arcsec": lambda x: math.acos(1 / x),
                "arccsc": lambda x: math.asin(1 / x),
                # Hyperbolic
                "sinh": math.sinh,
                "cosh": math.cosh,
                "tanh": math.tanh,
                "coth": lambda x: 1 / math.tanh(x),
                "sech": lambda x: 1 / math.cosh(x),
                "csch": lambda x: 1 / math.sinh(x),
                "asinh": math.asinh,
                "acosh": math.acosh,
                "atanh": math.atanh,
                "acoth": lambda x: math.atanh(1 / x),
                "asech": lambda x: math.acosh(1 / x),
                "acsch": lambda x: math.asinh(1 / x),
                "arcsinh": math.asinh,
                "arccosh": math.acosh,
                "arctanh": math.atanh,
                "arccoth": lambda x: math.atanh(1 / x),
                "arcsech": lambda x: math.acosh(1 / x),
                "arccsch": lambda x: math.asinh(1 / x),
                # Exponential & Logarithmic
                "exp": math.exp,
                "log": math.log10,
                "ln": math.log,
                # Powers & Roots
                "sqrt": math.sqrt,
                "cbrt": math.cbrt,
                # Rounding & Misc
                "abs": abs,
                "floor": math.floor,
                "ceil": math.ceil,
                "round": round,
                "trunc": math.trunc,
                "sign": lambda x: 1.0 if x > 0 else (-1.0 if x < 0 else 0.0),
                "sgn": lambda x: 1.0 if x > 0 else (-1.0 if x < 0 else 0.0),
                # Aggregation & Special
                "factorial": lambda x: float(math.factorial(int(x))),
                "fact": lambda x: float(math.factorial(int(x))),
                "gamma": math.gamma,
                "min": min,
                "max": max,
                "sum": sum,
                "prod": math.prod,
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
            return float(var)

        if isinstance(node, FuncNode):
            func_name = node.name
            if func_name not in self.env:
                raise NameError(f"Undefined variable or function: '{func_name}'")
            func = self.env[func_name]
            arg_val = self.evaluate(node.arg)
            if callable(func):
                return float(cast(Any, func)(arg_val))
            return float(func * arg_val)

        if isinstance(node, UnaryOpNode):
            val = self.evaluate(node.operand)
            return self._eval_unary_op(node.op, val)

        if isinstance(node, BinOpNode):
            left_val = self.evaluate(node.left)
            right_val = self.evaluate(node.right)
            return self._eval_binary_op(node.op, left_val, right_val)

        if isinstance(node, SiblingNode):
            result = 1.0
            for child in node.nodes:
                result *= self.evaluate(child)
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
