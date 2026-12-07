"""摸鱼提醒插件 — 打工人专属摸鱼日历。"""

from datetime import datetime
from typing import Optional

from white_salary.core.plugins.base import Plugin, PluginMeta

WEEKDAYS = ("周一", "周二", "周三", "周四", "周五", "周六", "周日")


class MoyuReminderPlugin(Plugin):
    meta = PluginMeta(
        name="moyu_reminder",
        version="2.0.0",
        description="打工人摸鱼日历与周末倒计时",
        author="WhiteSalary",
        roles=["interceptor", "tool_provider"],
    )

    @staticmethod
    def _calendar() -> str:
        weekday = datetime.now().weekday()
        days_to_weekend = 5 - weekday if weekday < 5 else 0
        days_to_monday = 7 - weekday if weekday > 0 else 0
        progress = "🐟" * (weekday + 1) + "⬜" * (6 - weekday)
        lines = [
            "🐟 摸鱼人日历 🐟",
            "",
            f"📅 今天是 {WEEKDAYS[weekday]}",
            f"📊 本周进度：{progress}",
            "",
        ]
        if weekday < 5:
            lines.append(f"⏰ 距离周末还有 {days_to_weekend} 天")
            lines.append("💪 再坚持一下！适当摸鱼有益身心！")
            if weekday == 4:
                lines.append("🎉 今天周五啦！胜利在望！")
            elif weekday == 0:
                lines.append("😫 周一综合症...加油打工人！")
        else:
            lines.append("🎉 今天是周末！好好休息！")
            lines.append(f"😱 距离周一还有 {days_to_monday} 天...")
        return "\n".join(lines)

    async def on_message(self, text: str, user_id: str = "") -> Optional[str]:
        if any(k in text for k in ("摸鱼日历", "摸鱼提醒", "离周末还有几天")):
            return self._calendar()
        return None

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_moyu_calendar",
                "description": "生成今日摸鱼人日历与周末倒计时",
                "parameters": {"type": "object", "properties": {}},
                "handler": self.handle_calendar,
            }
        ]

    async def handle_calendar(self) -> str:
        return self._calendar()
