"""安全计算器插件 — 纯 Python 递归下降算式解析（无 eval）。"""

import re
from typing import Optional

from white_salary.core.plugins.base import Plugin, PluginMeta

_TOKEN_PATTERN = r"\s*(?:(\d+(?:\.\d+)?)|(\*\*|[+\-*/%^()]))\s*"


def _safe_eval_expr(raw: str) -> float:
    expr = raw.replace("×", "*").replace("÷", "/").replace("^", "**").replace("（", "(").replace("）", ")")
    tokens: list[str] = []
    pos = 0
    while pos < len(expr):
        m = re.match(_TOKEN_PATTERN, expr[pos:])
        if not m:
            raise ValueError("包含不支持的字符")
        tokens.append(m.group(1) or m.group(2))
        pos += m.end()
    if not tokens or len(tokens) > 128:
        raise ValueError("表达式为空或过长")

    idx = 0

    def peek() -> Optional[str]:
        return tokens[idx] if idx < len(tokens) else None

    def consume() -> str:
        nonlocal idx
        tok = tokens[idx]
        idx += 1
        return tok

    def parse_expr() -> float:
        val = parse_term()
        while peek() in ("+", "-"):
            op = consume()
            rhs = parse_term()
            val = val + rhs if op == "+" else val - rhs
        return val

    def parse_term() -> float:
        val = parse_power()
        while peek() in ("*", "/", "%"):
            op = consume()
            rhs = parse_power()
            if op == "*":
                val *= rhs
            elif op == "/":
                if rhs == 0:
                    raise ZeroDivisionError("除数不能为零")
                val /= rhs
            else:
                if rhs == 0:
                    raise ZeroDivisionError("除数不能为零")
                val %= rhs
        return val

    def parse_power() -> float:
        base = parse_unary()
        if peek() == "**":
            consume()
            exp = parse_power()
            if abs(exp) > 1000 or (abs(base) > 1e6 and abs(exp) > 20):
                raise ValueError("幂运算数值过大")
            return base ** exp
        return base

    def parse_unary() -> float:
        if peek() == "+":
            consume()
            return parse_unary()
        if peek() == "-":
            consume()
            return -parse_unary()
        return parse_primary()

    def parse_primary() -> float:
        tok = peek()
        if tok == "(":
            consume()
            val = parse_expr()
            if peek() != ")":
                raise ValueError("括号未闭合")
            consume()
            return val
        if tok is not None and tok[0].isdigit():
            consume()
            return float(tok)
        raise ValueError("表达式格式不正确")

    result = parse_expr()
    if idx != len(tokens):
        raise ValueError("存在多余符号")
    return result


class CalculatorPlugin(Plugin):
    meta = PluginMeta(
        name="calculator",
        version="2.0.0",
        description="无 eval 的安全数学算式计算器",
        author="WhiteSalary",
        roles=["interceptor", "tool_provider"],
    )

    def _calculate(self, expression: str) -> str:
        text = (expression or "").strip()
        if not text:
            return "请提供要计算的表达式，例如：计算 (1+2)*3"
        try:
            res = _safe_eval_expr(text)
            if res == int(res) and abs(res) < 1e15:
                out = str(int(res))
            else:
                out = str(round(res, 6))
            return f"🔢 计算结果：{text} = {out}"
        except ZeroDivisionError:
            return "⚠️ 错误：除数不能为零！"
        except Exception as exc:
            return f"⚠️ 计算失败：{exc}"

    async def on_message(self, text: str, user_id: str = "") -> Optional[str]:
        m = re.match(r"^(?:计算|算一下)\s+(.+)$", text.strip())
        if not m:
            return None
        return self._calculate(m.group(1))

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_calc",
                "description": "使用插件安全计算器计算四则运算、括号、取模与幂运算表达式",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "expression": {"type": "string", "description": "数学算式，如 (1+2)*3 或 2^10"}
                    },
                    "required": ["expression"],
                },
                "handler": self.handle_calc,
            }
        ]

    async def handle_calc(self, expression: str = "") -> str:
        return self._calculate(expression)
