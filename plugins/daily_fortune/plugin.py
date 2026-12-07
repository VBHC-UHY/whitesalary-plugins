"""每日运势插件 — 按用户和日期生成每日专属运势。"""

import hashlib
import random
import re
from datetime import datetime
from typing import Optional

from white_salary.core.plugins.base import Plugin, PluginMeta


class DailyFortunePlugin(Plugin):
    meta = PluginMeta(
        name="daily_fortune",
        version="2.0.0",
        description="每天为用户生成专属运势预测",
        author="WhiteSalary",
        roles=["interceptor", "tool_provider"],
    )

    TRIGGERS = (r"今日运势", r"每日运势", r"算一卦", r"今天运气", r"看看.*运气")
    FORTUNE_LEVELS = (
        ("大吉", "🌟", "今天是你的幸运日！"),
        ("吉", "✨", "今天运气不错哦～"),
        ("中吉", "🌸", "平稳的一天，保持好心情"),
        ("小吉", "🍀", "小小的好运在等着你"),
        ("末吉", "🌿", "今天适合静心沉淀"),
        ("凶", "🌧️", "今天要小心行事"),
    )
    LUCKY_COLORS = ("红色", "蓝色", "绿色", "紫色", "金色", "粉色", "白色", "橙色")
    LUCKY_DIRECTIONS = ("东", "南", "西", "北", "东南", "东北", "西南", "西北")

    def _build_fortune(self, user_id: str) -> str:
        now = datetime.now()
        today_key = now.strftime("%Y-%m-%d")
        seed = int(hashlib.md5(f"{user_id or 'default'}_{today_key}".encode("utf-8")).hexdigest()[:8], 16)
        rng = random.Random(seed)
        level, emoji, desc = rng.choice(self.FORTUNE_LEVELS)
        lucky_num = rng.randint(1, 99)
        lucky_color = rng.choice(self.LUCKY_COLORS)
        lucky_dir = rng.choice(self.LUCKY_DIRECTIONS)

        def stars() -> str:
            n = rng.randint(1, 5)
            return "⭐" * n + "☆" * (5 - n)

        today_cn = f"{now.year}年{now.month:02d}月{now.day:02d}日"
        return (
            f"🔮 {today_cn} 运势\n\n"
            f"{emoji} 今日运势：【{level}】\n{desc}\n\n"
            f"📊 详细运势：\n"
            f"  💕 爱情：{stars()}\n"
            f"  💰 财运：{stars()}\n"
            f"  💼 事业：{stars()}\n"
            f"  💪 健康：{stars()}\n\n"
            f"🎯 幸运指南：\n"
            f"  🔢 幸运数字：{lucky_num}\n"
            f"  🎨 幸运颜色：{lucky_color}\n"
            f"  🧭 幸运方位：{lucky_dir}\n\n"
            f"✨ 祝你今天好运！"
        )

    async def on_message(self, text: str, user_id: str = "") -> Optional[str]:
        if any(re.search(pat, text, re.IGNORECASE) for pat in self.TRIGGERS):
            return self._build_fortune(user_id)
        return None

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_daily_fortune",
                "description": "生成某位用户今天的每日运势报告（同一天结果固定）",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "string", "description": "用户标识，可留空"}
                    },
                },
                "handler": self.handle_fortune,
            }
        ]

    async def handle_fortune(self, user_id: str = "default") -> str:
        return self._build_fortune(user_id)
