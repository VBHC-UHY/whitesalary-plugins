"""多面骰子插件 — 支持 NdM 与中文掷骰表达式。"""

import random
import re
from typing import Optional

from white_salary.core.plugins.base import Plugin, PluginMeta


class DiceRollPlugin(Plugin):
    meta = PluginMeta(
        name="dice_roll",
        version="2.0.0",
        description="支持多种骰子的投掷功能（TRPG / 桌游 / 决策）",
        author="WhiteSalary",
        roles=["interceptor", "tool_provider"],
    )

    TRIGGERS = (r"掷骰子", r"投骰子", r"扔骰子", r"\broll\b", r"\b\d+d\d+\b", r"\d+\s*个.*?骰")
    DICE_NAMES = {4: "四面骰", 6: "六面骰", 8: "八面骰", 10: "十面骰", 12: "十二面骰", 20: "二十面骰", 100: "百面骰"}
    DICE_EMOJIS = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}

    def _parse(self, text: str) -> tuple[int, int]:
        m = re.search(r"(\d+)d(\d+)", text, re.IGNORECASE)
        if m:
            return max(1, min(int(m.group(1)), 100)), max(2, min(int(m.group(2)), 1000))
        m2 = re.search(r"(\d+)\s*个.*?(\d+)\s*面", text)
        if m2:
            return max(1, min(int(m2.group(1)), 100)), max(2, min(int(m2.group(2)), 1000))
        return 1, 6

    def _roll_and_format(self, count: int, sides: int) -> str:
        count = max(1, min(int(count), 100))
        sides = max(2, min(int(sides), 1000))
        results = [random.randint(1, sides) for _ in range(count)]
        dice_name = self.DICE_NAMES.get(sides, f"{sides}面骰")
        total = sum(results)

        if count == 1:
            r = results[0]
            res_str = f"{self.DICE_EMOJIS[r]} {r}" if (sides == 6 and r in self.DICE_EMOJIS) else str(r)
        elif sides == 6:
            res_str = " + ".join(f"{self.DICE_EMOJIS.get(r, '')} {r}" for r in results)
        else:
            res_str = " + ".join(str(r) for r in results)

        lines = [f"🎲 投掷 {count} 个{dice_name}", "", f"结果：{res_str}"]
        if count > 1:
            lines.append(f"总和：{total} | 平均：{total / count:.1f} | 最大：{max(results)} | 最小：{min(results)}")
        elif results[0] == sides:
            lines.append("🎉 大成功！满点！")
        elif results[0] == 1:
            lines.append("😅 大失败...最小点")
        return "\n".join(lines)

    async def on_message(self, text: str, user_id: str = "") -> Optional[str]:
        if any(re.search(pat, text, re.IGNORECASE) for pat in self.TRIGGERS):
            c, s = self._parse(text)
            return self._roll_and_format(c, s)
        return None

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_dice_roll",
                "description": "投掷多面骰子，支持指定数量与面数（如 2d20）",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "count": {"type": "integer", "description": "骰子数量（1-100）", "default": 1},
                        "sides": {"type": "integer", "description": "骰子面数（2-1000）", "default": 6},
                    },
                },
                "handler": self.handle_roll,
            }
        ]

    async def handle_roll(self, count: int = 1, sides: int = 6) -> str:
        return self._roll_and_format(count, sides)
