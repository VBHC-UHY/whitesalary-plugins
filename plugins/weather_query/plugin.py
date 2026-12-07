"""离线趣味天气示例插件 — 零权限新版 Plugin 参考模板。"""

import logging
import random
from typing import Optional

from white_salary.core.plugins.base import Plugin, PluginMeta

logger = logging.getLogger(__name__)


class WeatherQueryPlugin(Plugin):
    meta = PluginMeta(
        name="weather_query",
        version="2.0.0",
        author="WhiteSalary",
        description="零权限离线趣味天气播报示例插件",
        roles=["interceptor", "tool_provider"],
    )

    WEATHER_DATA = {
        "晴": ("阳光明媚，适合出门散步~", "今天天气超好！", "蓝天白云，心情也变好了呢"),
        "多云": ("云朵飘飘的一天", "不冷不热刚刚好", "天阴阴的，但不会下雨"),
        "雨": ("记得带伞哦~", "雨天适合宅在家", "淅淅沥沥的小雨，很有诗意呢"),
        "雪": ("下雪啦！好想堆雪人", "注意保暖哦~", "银装素裹的世界"),
    }

    async def on_load(self) -> None:
        logger.info(f"[Plugin] {self.meta.name} v{self.meta.version} 已加载")

    def _mock_report(self) -> str:
        weather = random.choice(list(self.WEATHER_DATA.keys()))
        temp = random.randint(15, 30)
        desc = random.choice(self.WEATHER_DATA[weather])
        return f"🌤️ 趣味播报：现在天气{weather}，气温 {temp}℃~\n{desc}（离线模拟示例）"

    async def on_message(self, text: str, user_id: str = "") -> Optional[str]:
        if any(k in text for k in ("趣味天气", "模拟天气")):
            return self._mock_report()
        return None

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_mock_weather",
                "description": "生成一条离线趣味模拟天气播报（教学示例插件）",
                "parameters": {"type": "object", "properties": {}},
                "handler": self.handle_mock_weather,
            }
        ]

    async def handle_mock_weather(self) -> str:
        return self._mock_report()
