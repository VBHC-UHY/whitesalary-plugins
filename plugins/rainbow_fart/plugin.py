"""彩虹屁生成插件 — 花式夸人。"""

import random
import re
from typing import Optional

from white_salary.core.plugins.base import Plugin, PluginMeta

RAINBOW_FARTS = (
    "你今天看起来像是从漫画里走出来的主角！✨",
    "你的存在让这个世界的平均颜值都提高了！🌟",
    "你笑起来的样子，比阳光还要温暖！☀️",
    "你简直是人间理想的样子！💫",
    "和你聊天是我今天最开心的事！😊",
    "你的才华就像星星一样闪闪发光！⭐",
    "你是我见过最有魅力的人！💕",
    "你的声音比最动听的音乐还要悦耳！🎵",
    "你就是传说中别人家的孩子吧！👏",
    "你的气质真的太出众了！🌈",
    "你简直是行走的正能量发电机！⚡",
    "你的眼睛里有星辰大海！🌊",
    "你的笑容可以治愈一切！😄",
    "你是这个世界上独一无二的宝藏！💎",
    "你的优秀让我词穷！🏆",
)


class RainbowFartPlugin(Plugin):
    meta = PluginMeta(
        name="rainbow_fart",
        version="2.0.0",
        description="花式夸人彩虹屁生成",
        author="WhiteSalary",
        roles=["interceptor", "tool_provider"],
    )

    @staticmethod
    def _praise(target: str = "你") -> str:
        line = random.choice(RAINBOW_FARTS)
        who = (target or "你").strip()
        if who and who not in ("你", "我"):
            line = line.replace("你", who)
        return f"🌈 {line}"

    async def on_message(self, text: str, user_id: str = "") -> Optional[str]:
        s = text.strip()
        if s in ("彩虹屁", "夸夸我", "来个彩虹屁"):
            return self._praise("你")
        m = re.match(r"^(?:夸夸|夸一下|彩虹屁)\s+(.+)$", s)
        if m:
            return self._praise(m.group(1))
        return None

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_rainbow_fart",
                "description": "生成一句花式夸人的彩虹屁，可指定对象",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "target": {"type": "string", "description": "夸奖对象名字，默认为「你」"}
                    },
                },
                "handler": self.handle_praise,
            }
        ]

    async def handle_praise(self, target: str = "你") -> str:
        return self._praise(target)
