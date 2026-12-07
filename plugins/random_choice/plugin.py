"""随机选择插件 — 帮你告别选择困难症。"""

import random
import re
from typing import Optional

from white_salary.core.plugins.base import Plugin, PluginMeta


class RandomChoicePlugin(Plugin):
    meta = PluginMeta(
        name="random_choice",
        version="2.0.0",
        description="从多个选项中随机帮你做决定",
        author="WhiteSalary",
        roles=["interceptor", "tool_provider"],
    )

    @staticmethod
    def _choose(options: list[str]) -> str:
        clean = [str(o).strip() for o in (options or []) if str(o).strip()]
        if len(clean) < 2:
            return "请提供至少两个选项让我帮你选择！用法：帮我选 火锅 烤肉 寿司"
        picked = random.choice(clean)
        templates = (
            f"🎯 我选择了：{picked}！就这个了！",
            f"✨ 命运之轮指向了：{picked}！",
            f"🎲 随机结果：{picked}！别犹豫了！",
            f"💫 我觉得 {picked} 不错！",
            f"🔮 经过深思熟虑...选 {picked}！",
        )
        return random.choice(templates)

    async def on_message(self, text: str, user_id: str = "") -> Optional[str]:
        m = re.match(r"^(?:帮我选|随机选|随机选择)\s+(.+)$", text.strip())
        if not m:
            return None
        opts = [x for x in re.split(r"[\s,，、/]+", m.group(1).strip()) if x]
        return self._choose(opts)

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_random_choice",
                "description": "从给定选项列表中随机选择一个结果",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "options": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "至少两个待选项",
                        }
                    },
                    "required": ["options"],
                },
                "handler": self.handle_choice,
            }
        ]

    async def handle_choice(self, options: Optional[list[str]] = None) -> str:
        return self._choose(options or [])
