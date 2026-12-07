"""星座运势插件 — 十二星座今日运势。"""

import hashlib
import random
from datetime import datetime
from typing import Optional

from white_salary.core.plugins.base import Plugin, PluginMeta

ZODIAC_SIGNS = {
    "白羊座": "♈", "金牛座": "♉", "双子座": "♊", "巨蟹座": "♋",
    "狮子座": "♌", "处女座": "♍", "天秤座": "♎", "天蝎座": "♏",
    "射手座": "♐", "摩羯座": "♑", "水瓶座": "♒", "双鱼座": "♓",
}
LUCKY_COLORS = ("红色", "蓝色", "绿色", "紫色", "金色", "白色", "粉色")


class ZodiacPlugin(Plugin):
    meta = PluginMeta(
        name="zodiac",
        version="2.0.0",
        description="查询十二星座今日运势",
        author="WhiteSalary",
        roles=["interceptor", "tool_provider"],
    )

    @staticmethod
    def _query(sign: str) -> str:
        clean = (sign or "").strip()
        if not clean:
            return f"请告诉我你的星座！可选：{'、'.join(ZODIAC_SIGNS.keys())}"
        if not clean.endswith("座"):
            clean = clean + "座"
        if clean not in ZODIAC_SIGNS:
            return f"⚠️ 未知星座：{clean}\n可选：{'、'.join(ZODIAC_SIGNS.keys())}"

        today = datetime.now().strftime("%Y-%m-%d")
        seed = int(hashlib.md5(f"{clean}_{today}".encode("utf-8")).hexdigest()[:8], 16)
        rng = random.Random(seed)
        emoji = ZODIAC_SIGNS[clean]
        overall = rng.randint(60, 100)
        love = rng.randint(60, 100)
        career = rng.randint(60, 100)
        wealth = rng.randint(60, 100)
        color = rng.choice(LUCKY_COLORS)
        num = rng.randint(1, 9)

        def bar(score: int) -> str:
            s = score // 20
            return "★" * s + "☆" * (5 - s)

        tip = "今天运势不错，适合开展新计划！" if overall >= 80 else "稳扎稳打，保持好节奏。"
        return (
            f"{emoji} {clean}今日运势 {emoji}\n\n"
            f"📅 日期：{today}\n"
            f"⭐ 综合运势：{bar(overall)} {overall}分\n"
            f"💕 爱情运势：{bar(love)} {love}分\n"
            f"💼 事业运势：{bar(career)} {career}分\n"
            f"💰 财富运势：{bar(wealth)} {wealth}分\n\n"
            f"🎨 幸运颜色：{color} | 🔢 幸运数字：{num}\n"
            f"💡 今日提醒：{tip}"
        )

    async def on_message(self, text: str, user_id: str = "") -> Optional[str]:
        if "运势" not in text and "星座" not in text:
            return None
        for sign in ZODIAC_SIGNS:
            short = sign[:-1]
            if sign in text or (short in text and ("运势" in text or "星座" in text)):
                return self._query(sign)
        if "星座运势" in text:
            return self._query("")
        return None

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_zodiac_fortune",
                "description": "查询指定星座今天的运势详情",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "sign": {"type": "string", "description": "星座名，如 白羊座 / 水瓶座"}
                    },
                    "required": ["sign"],
                },
                "handler": self.handle_zodiac,
            }
        ]

    async def handle_zodiac(self, sign: str = "") -> str:
        return self._query(sign)
