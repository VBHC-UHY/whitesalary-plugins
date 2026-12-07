"""实时天气查询插件 — 经 wttr.in 查询实时天气（需要声明 network 权限）。"""

import re
from typing import Optional

import aiohttp

from white_salary.core.plugins.base import Plugin, PluginMeta


class WeatherPlugin(Plugin):
    meta = PluginMeta(
        name="weather",
        version="2.0.0",
        description="查询全国各地实时天气信息（需 network 权限）",
        author="WhiteSalary",
        roles=["interceptor", "tool_provider"],
    )

    @staticmethod
    def _weather_emoji(desc: str) -> str:
        for kw, em in (("晴", "☀️"), ("多云", "⛅"), ("阴", "☁️"), ("雷", "⛈️"), ("雨", "🌧️"), ("雪", "❄️"), ("雾", "🌫️")):
            if kw in desc:
                return em
        return "🌤️"

    async def _fetch_weather(self, city: str) -> str:
        target = (city or "").strip()
        if not target:
            return "请告诉我要查哪个城市的天气，例如：查天气 北京"
        url = f"https://wttr.in/{target}?format=j1&lang=zh"
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=8)) as resp:
                    if resp.status != 200:
                        return f"暂时查不到「{target}」的天气（HTTP {resp.status}），请稍后再试。"
                    data = await resp.json()
            cur = (data.get("current_condition") or [{}])[0]
            zh_list = cur.get("lang_zh") or []
            desc = (zh_list[0].get("value") if zh_list else None) or ((cur.get("weatherDesc") or [{}])[0].get("value", "未知"))
            temp = cur.get("temp_C", "?")
            feels = cur.get("FeelsLikeC", "?")
            humidity = cur.get("humidity", "?")
            wind = cur.get("windspeedKmph", "?")
            emoji = self._weather_emoji(desc)
            return (
                f"🌍 {target} 实时天气\n\n"
                f"{emoji} 天气：{desc}\n"
                f"🌡️ 温度：{temp}°C（体感 {feels}°C）\n"
                f"💧 湿度：{humidity}% | 💨 风速：{wind} km/h"
            )
        except Exception as exc:
            return f"查询「{target}」天气失败：{type(exc).__name__}，请确认网络畅通后重试。"

    async def on_message(self, text: str, user_id: str = "") -> Optional[str]:
        m = re.match(r"^(?:查天气|实时天气)\s+(.+)$", text.strip())
        if not m:
            return None
        return await self._fetch_weather(m.group(1))

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_weather",
                "description": "联网查询指定城市的实时天气、温度、湿度与风速",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {"type": "string", "description": "城市名称，例如 北京、上海"}
                    },
                    "required": ["city"],
                },
                "handler": self.handle_weather,
            }
        ]

    async def handle_weather(self, city: str = "") -> str:
        return await self._fetch_weather(city)
