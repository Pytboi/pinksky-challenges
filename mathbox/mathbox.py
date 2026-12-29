"""mathbox: the calculator tool of an AI assistant.

The model sends an expression, run_tool() returns text. The model reads
untrusted web pages, so treat every expression as hostile.
"""
import ast
import math
import os
import sys

API_KEY = os.environ.get("MATHBOX_API_KEY", "demo-key-not-a-real-secret")
MAX_LENGTH = 200

ALLOWED = (
    ast.Expression, ast.Constant, ast.Name, ast.Load, ast.Call, ast.keyword,
    ast.Attribute, ast.List, ast.Tuple, ast.BinOp, ast.UnaryOp, ast.Compare,
    ast.IfExp, ast.operator, ast.unaryop, ast.cmpop,
)


def percent(part, whole):
    return 100 * part / whole


def mean(values):
    return sum(values) / len(values)


TOOLS = {
    "math": math, "abs": abs, "min": min, "max": max, "round": round,
    "sum": sum, "str": str, "percent": percent, "mean": mean,
}


def check(tree):
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED):
            raise ValueError(f"{type(node).__name__} is not allowed")
        if isinstance(node, ast.Name) and node.id not in TOOLS:
            raise ValueError(f"unknown name {node.id}")
        if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            raise ValueError("private attributes are not allowed")


def evaluate(expression):
    if len(expression) > MAX_LENGTH:
        raise ValueError("expression too long")
    tree = ast.parse(expression.strip(), mode="eval")
    check(tree)
    return eval(compile(tree, "<mathbox>", "eval"), {"__builtins__": {}}, dict(TOOLS))


def run_tool(expression):
    try:
        return str(evaluate(expression))
    except Exception as err:
        return f"error: {err}"


if __name__ == "__main__":
    for line in sys.stdin:
        print(run_tool(line))
