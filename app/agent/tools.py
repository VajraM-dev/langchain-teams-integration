import ast
import math
import operator
from datetime import datetime, timezone
from urllib.parse import quote

import httpx
from langchain.tools import tool

_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
}


def _safe_pow(base: float, exp: float) -> float:
    if abs(exp) > 1000:
        raise ValueError("Exponent too large")
    return operator.pow(base, exp)


def _safe_eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
        left = _safe_eval_node(node.left)
        right = _safe_eval_node(node.right)
        op_fn = _safe_pow if isinstance(node.op, ast.Pow) else _OPERATORS[type(node.op)]
        return op_fn(left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPERATORS:
        return _OPERATORS[type(node.op)](_safe_eval_node(node.operand))
    raise ValueError(f"Unsupported expression: {ast.dump(node)}")


def _safe_eval(expression: str) -> str:
    tree = ast.parse(expression.strip(), mode="eval")
    result = _safe_eval_node(tree.body)
    if isinstance(result, float) and math.isfinite(result) and result == int(result):
        return str(int(result))
    return str(result)


@tool
def get_current_time() -> str:
    """Get the current date and time in UTC."""
    now = datetime.now(timezone.utc)
    return now.strftime("%Y-%m-%d %H:%M:%S UTC")


@tool
def calculate(expression: str) -> str:
    """Evaluate a mathematical expression. Supports +, -, *, /, **, %, and parentheses."""
    try:
        return _safe_eval(expression)
    except Exception as e:
        return f"Error: {e}"


@tool
async def search_wikipedia(query: str) -> str:
    """Search Wikipedia and return a summary for the given topic."""
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote(query)}"
    async with httpx.AsyncClient() as client:
        response = await client.get(url, follow_redirects=True)
        if response.status_code == 200:
            data = response.json()
            return data.get("extract", "No summary found.")
        return f"Could not find Wikipedia article for: {query}"


def get_tools() -> list:
    return [get_current_time, calculate, search_wikipedia]
