from main import DesmosPipeline


def run_examples() -> None:
    pipeline = DesmosPipeline(debug=False)

    print("=" * 60)
    print(" DESMOS PIPELINE - STANDARD FUNCTIONS & CONSTANTS EXAMPLES")
    print("=" * 60)

    categories: dict[str, list[str]] = {
        "1. Standard Constants": [
            "pi",
            "e",
            "tau",
            "tau / pi",
        ],
        "2. Trigonometric & Reciprocal Functions": [
            "sin(pi / 2)",
            "cos(0)",
            "tan(pi / 4)",
            "cot(pi / 4)",
            "sec(0)",
            "csc(pi / 2)",
        ],
        "3. Inverse Trigonometric Functions": [
            "asin(1)",
            "acos(1)",
            "atan(1)",
            "arcsin(1)",
            "arccos(1)",
            "arctan(1)",
        ],
        "4. Hyperbolic & Inverse Hyperbolic Functions": [
            "sinh(0)",
            "cosh(0)",
            "tanh(0)",
            "sech(0)",
            "asinh(0)",
            "acosh(1)",
            "atanh(0)",
        ],
        "5. Exponential & Logarithmic Functions": [
            "exp(1)",
            "exp(0)",
            "ln(e)",
            "log(100)",
            "ln(e^3)",
        ],
        "6. Roots & Powers": [
            "sqrt(64)",
            "cbrt(27)",
            "sqrt(3^2 + 4^2)",
            "cbrt(2^3)",
        ],
        "7. Rounding, Absolute Value & Sign": [
            "abs(0 - 15)",
            "floor(7 / 2)",
            "ceil(7 / 2)",
            "round(7 / 2)",
            "trunc(0 - 7 / 2)",
            "sign(0 - 42)",
            "sgn(42)",
        ],
        "8. Combinatorics & Special Functions": [
            "factorial(5)",
            "fact(6)",
            "gamma(5)",
        ],
        "9. Composite Expressions & Identities": [
            "sin(pi / 6)^2 + cos(pi / 6)^2",
            "cosh(1)^2 - sinh(1)^2",
            "sqrt(1 + tan(pi / 4)^2)",
            "exp(ln(10))",
        ],
    }

    for category, expressions in categories.items():
        print(f"\n{category}")
        print("-" * len(category))
        for expr in expressions:
            try:
                result = pipeline.run(expr)
                print(f"  {expr:<32} => {result}")
            except Exception as e:
                print(f"  {expr:<32} => ERROR: {e}")

    # Environment Example with Persistent State
    print("\n10. Environment Session with Variables")
    print("-" * 40)
    with pipeline.env() as env:
        stmts = [
            "t = pi / 4",
            "r = 5",
            "x = r * cos(t)",
            "y = r * sin(t)",
            "d = sqrt(x^2 + y^2)",
        ]
        for stmt in stmts:
            val = env.run(stmt)
            print(f"  env: {stmt:<28} => {val}")

    print("\n" + "=" * 60)
    print(" All examples completed.")
    print("=" * 60)


if __name__ == "__main__":
    run_examples()
