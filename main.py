import sys
import matplotlib.pyplot as plt
from typing import Any, Optional

from lexer import Lexer
from parser import Parser, ASTNode
from evaluator import Evaluator


class Environment:
    """A persistent evaluation environment."""

    def __init__(self, debug: bool = False):
        self.debug = debug
        self.variables: dict[str, Any] = {}

    def run(self, expression: str) -> Any:
        """Parse and evaluate one expression in this environment."""
        pipeline = DesmosPipeline(debug=self.debug)

        ast = pipeline.process(expression)
        if ast is None:
            raise SyntaxError(f"Failed to parse: {expression}")

        return pipeline.eval_ast(ast, self.variables)

    def run_sample(
        self,
        expression: str,
        var_name: str,
        x_min: float,
        x_max: float,
        points: int,
    ) -> tuple[list[float], list[float]]:
        """Parse and sample an expression in this environment."""
        pipeline = DesmosPipeline(debug=self.debug)

        ast = pipeline.process(expression)
        if ast is None:
            raise SyntaxError(f"Failed to parse: {expression}")

        return pipeline.sample_ast(
            ast,
            var_name,
            x_min,
            x_max,
            points,
            self.variables,
        )

    def __enter__(self) -> "Environment":
        return self

    def __exit__(
        self, exc_type: type[BaseException], exc_value: BaseException, traceback: Any
    ) -> None:
        pass


class DesmosPipeline:
    """Coordinates lexing, parsing, evaluation, and sampling."""

    def __init__(self, debug: bool = False):
        self.debug = debug

    def process(self, expression: str) -> Optional[ASTNode]:
        """Lex and parse a single expression."""
        try:
            lexer = Lexer(expression)
            tokens = lexer.tokenize()

            if self.debug:
                print(f"[DEBUG] Tokens: {tokens}")

            parser = Parser(tokens)
            ast = parser.parse()

            if self.debug:
                print(f"[DEBUG] AST: {ast}")

            return ast

        except Exception as e:
            print(
                f"[ERROR] Failed to process '{expression}': {e}",
                file=sys.stderr,
            )
            return None

    def eval_ast(
        self,
        ast: ASTNode,
        variables: Optional[dict[str, Any]] = None,
    ) -> Any:
        """Evaluate an AST using the supplied environment."""
        if variables is None:
            variables = {}

        evaluator = Evaluator(variables)

        if self.debug:
            print(f"[DEBUG] Variables: {variables}")

        result = evaluator.evaluate(ast)

        if self.debug:
            print(f"[DEBUG] Result: {result}")

        return result

    def run(
        self,
        expression: str,
        variables: Optional[dict[str, Any]] = None,
    ) -> Any:
        """Parse and evaluate one expression."""
        ast = self.process(expression)

        if ast is None:
            raise SyntaxError(f"Failed to parse: {expression}")

        return self.eval_ast(ast, variables)

    def env(self) -> Environment:
        """Create a new independent evaluation environment."""
        return Environment(debug=self.debug)

    def run_env(self, expressions: list[str]) -> dict[str, Any]:
        """Run multiple expressions in one shared environment."""
        variables: dict[str, Any] = {}
        results: dict[str, Any] = {}

        for expression in expressions:
            result = self.run(expression, variables)
            results[expression] = result

        return results

    def run_env_batch(
        self,
        batches: list[list[str]],
    ) -> list[dict[str, Any]]:
        """Run multiple batches."""
        return [self.run_env(expressions) for expressions in batches]

    def run_batch(self, expressions: list[str]) -> dict[str, Any]:
        """Run expressions independently."""
        results: dict[str, Any] = {}

        print(f"=== Running Batch Test ({len(expressions)} expressions) ===")

        for idx, expression in enumerate(expressions, 1):
            print(f"\n[{idx}/{len(expressions)}] Expr: {expression}")

            try:
                result = self.run(expression)
                results[expression] = result

                print(f"[{idx}/{len(expressions)}] Result: {result}")

            except Exception as e:
                print(f"[ERROR] Failed: {e}")
                results[expression] = None

        return results

    def sample_ast(
        self,
        ast: ASTNode,
        var_name: str,
        x_min: float,
        x_max: float,
        points: int,
        variables: Optional[dict[str, Any]] = None,
    ) -> tuple[list[float], list[float]]:
        """Sample an AST over a range of values."""

        if points < 2:
            raise ValueError("points must be at least 2")

        env = {} if variables is None else dict(variables)

        step = (x_max - x_min) / (points - 1)

        x_values = [x_min + i * step for i in range(points)]
        y_values: list[float] = []

        evaluator = Evaluator(env)

        for x in x_values:
            evaluator.env[var_name] = x

            try:
                y = evaluator.evaluate(ast)
                y_values.append(float(y))
            except Exception:
                y_values.append(float("nan"))

        return x_values, y_values

    def sample(
        self,
        expression: str,
        var_name: str,
        x_min: float,
        x_max: float,
        points: int,
        variables: Optional[dict[str, Any]] = None,
    ) -> tuple[list[float], list[float]]:
        """Parse and sample an expression."""

        ast = self.process(expression)

        if ast is None:
            raise SyntaxError(f"Failed to parse: {expression}")

        return self.sample_ast(
            ast,
            var_name,
            x_min,
            x_max,
            points,
            variables,
        )

    def plot(
        self,
        xs: list[float],
        ys: list[float],
        expression: str,
    ) -> None:
        """Samples and plots an expression with sensible default settings."""
        plt.plot(xs, ys, label=expression)  # type: ignore

        plt.axhline(0, color="black", linewidth=0.8)  # type: ignore
        plt.axvline(0, color="black", linewidth=0.8)  # type: ignore

        plt.title(expression)  # type: ignore

        plt.grid(True, alpha=0.4)  # type: ignore
        plt.legend()  # type: ignore

        plt.tight_layout()  # type: ignore
        plt.show()  # type: ignore

    def repl(self):
        """Starts an interactive REPL session."""
        print("=== Desmos Parser REPL ===")
        print("Type 'exit' or 'quit' to stop.\n")

        variables: dict[str, Any] = {}

        while True:
            try:
                expression = input("desmos > ").strip()

                if not expression:
                    continue

                if expression.lower() in ("exit", "quit"):
                    print("Exiting REPL.")
                    break

                try:
                    result = self.run(expression, variables)
                    print(f"Result: {result}")

                except Exception as e:
                    print(
                        f"[ERROR] Evaluation failed: {e}",
                        file=sys.stderr,
                    )

            except (KeyboardInterrupt, EOFError):
                print("\nExiting REPL.")
                break


if __name__ == "__main__":
    pipeline = DesmosPipeline(debug=True)

    # == Single independent line ==
    # print(pipeline.run("2 + 3"))

    # == Independent batch ==
    # pipeline.run_batch(
    #     [
    #         "2 + 3",
    #         "4 * 5",
    #         "10 / 2",
    #         "2 ^ 8",
    #     ]
    # )

    # == Multiple lines in one environment ==
    # with pipeline.env() as env:
    #     print(env.run("a = 5"))
    #     print(env.run("b = 10"))
    #     print(env.run("c = a + b"))
    #     print(env.run("d = c * 2"))

    # == Multiple independent environments ==
    # pipeline.run_env_batch(
    #     [
    #         [
    #             "a = 5",
    #             "b = 10",
    #             "c = a + b",
    #         ],
    #         [
    #             "a = 100",
    #             "b = 200",
    #             "c = a + b",
    #         ],
    #     ]
    # )

    # == Run a whole environment as one batch ==
    # print(
    #     pipeline.run_env(
    #         [
    #             "x = 2",
    #             "y = x ^ 2",
    #             "z = y + x",
    #         ]
    #     )
    # )

    # == Sample an expression ==
    # xs, ys = pipeline.sample(
    #     "x ^ 2",
    #     var_name="x",
    #     x_min=-10,
    #     x_max=10,
    #     points=1000,
    # )

    # plt.plot(xs, ys)  # type: ignore
    # plt.show()  # type: ignore

    # == Sample using an environment ==
    # with pipeline.env() as env:
    #     env.run("a = 4")

    #     expr: str = "sqrt(1 + sin(x)^2)"
    #     xs, ys = env.run_sample(
    #         expr,
    #         var_name="x",
    #         x_min=-10,
    #         x_max=10,
    #         points=1000,
    #     )

    #     pipeline.plot(
    #         xs,
    #         ys,
    #         expression=expr,
    #     )

    # == REPL ==
    pipeline.repl()
