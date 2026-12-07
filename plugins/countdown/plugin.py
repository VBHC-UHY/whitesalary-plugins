"""倒数计时插件 — 计算距离目标日期的天数。"""

import re
from datetime import date, datetime
from typing import Optional

from white_salary.core.plugins.base import Plugin, PluginMeta


class CountdownPlugin(Plugin):
    meta = PluginMeta(
        name="countdown",
        version="2.0.0",
        description="计算距离目标日期还有多少天",
        author="WhiteSalary",
        roles=["interceptor", "tool_provider"],
    )

    @staticmethod
    def _calc(target_date: str, event_name: str = "目标日期") -> str:
        clean = (target_date or "").strip()
        if not clean:
            return "请告诉我目标日期，用法：距离2026-12-31还有几天"
        fmt = "%Y-%m-%d" if "-" in clean else ("%Y/%m/%d" if "/" in clean else "")
        if not fmt:
            return "日期格式不正确，请使用 YYYY-MM-DD 格式"
        try:
            target = datetime.strptime(clean, fmt).date()
        except ValueError:
            return "日期格式不正确，请使用 YYYY-MM-DD 格式"
        delta = (target - date.today()).days
        label = (event_name or "目标日期").strip()
        if delta > 0:
            return f"📅 距离 {label} 还有 {delta} 天！（目标日期：{clean}）"
        if delta == 0:
            return f"🎉 今天就是 {label}！"
        return f"📅 {label} 已经过去了 {abs(delta)} 天（{clean}）"

    async def on_message(self, text: str, user_id: str = "") -> Optional[str]:
        s = text.strip()
        m1 = re.search(r"距离\s*(\d{4}[-/]\d{1,2}[-/]\d{1,2})\s*(?:还有|还剩|多少天|几天)", s)
        if m1:
            return self._calc(m1.group(1))
        m2 = re.match(r"^(?:倒数|倒计时)\s+(\d{4}[-/]\d{1,2}[-/]\d{1,2})(?:\s+(.+))?$", s)
        if m2:
            return self._calc(m2.group(1), m2.group(2) or "目标日期")
        return None

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_countdown",
                "description": "计算距离指定目标日期还有多少天",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "target_date": {"type": "string", "description": "目标日期，格式 YYYY-MM-DD"},
                        "event_name": {"type": "string", "description": "事件名称，可选"},
                    },
                    "required": ["target_date"],
                },
                "handler": self.handle_countdown,
            }
        ]

    async def handle_countdown(self, target_date: str = "", event_name: str = "目标日期") -> str:
        return self._calc(target_date, event_name)
