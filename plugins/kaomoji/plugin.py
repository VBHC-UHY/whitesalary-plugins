"""颜文字生成插件 — 按心情随机生成可爱颜文字。"""

import random
from typing import Optional

from white_salary.core.plugins.base import Plugin, PluginMeta

KAOMOJI = {
    "开心": ["(◕‿◕)", "(｡◕‿◕｡)", "(✿◠‿◠)", "٩(◕‿◕｡)۶", "(◠‿◠)", "(*^▽^*)", "(≧▽≦)", "ヽ(>∀<☆)ノ"],
    "难过": ["(╥﹏╥)", "(；′⌒`)", "(´;ω;`)", "(っ˘̩╭╮˘̩)っ", "( ´_ゝ`)", "(T_T)", "(;_;)"],
    "生气": ["(╯°□°)╯︵ ┻━┻", "(ノಠ益ಠ)ノ", "(`Д´)", "(≧Д≦)", "ヽ(`Д´)ノ"],
    "惊讶": ["(°o°)", "(O.O)", "Σ(°△°|||)", "(⊙_⊙)", "∑(゜Д゜;)"],
    "爱心": ["(♥ω♥*)", "(◍•ᴗ•◍)❤", "(´,,•ω•,,)♡", "♡(ŐωŐ人)", "(◕‿◕)♡"],
    "可爱": ["(◕ᴗ◕✿)", "(｡♥‿♥｡)", "(●'◡'●)", "ヾ(◍°∇°◍)ﾉﾞ", "(◠‿・)—☆"],
    "无语": ["(￣_￣|||)", "(−_−) zzZ", "(¬_¬)", "( ˘_˘ )", "┐(´д`)┌"],
}


class KaomojiPlugin(Plugin):
    meta = PluginMeta(
        name="kaomoji",
        version="2.0.0",
        description="按心情生成可爱颜文字",
        author="WhiteSalary",
        roles=["interceptor", "tool_provider"],
    )

    @staticmethod
    def _pick(mood: str = "") -> str:
        clean = (mood or "").strip()
        if clean in KAOMOJI:
            return f"这是{clean}的颜文字：{random.choice(KAOMOJI[clean])}"
        chosen_mood = random.choice(list(KAOMOJI.keys()))
        return f"随机颜文字（{chosen_mood}）：{random.choice(KAOMOJI[chosen_mood])}\n可选心情：{'、'.join(KAOMOJI.keys())}"

    async def on_message(self, text: str, user_id: str = "") -> Optional[str]:
        if "颜文字" not in text:
            return None
        for mood in KAOMOJI:
            if mood in text:
                return self._pick(mood)
        return self._pick("")

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_kaomoji",
                "description": "根据心情生成颜文字（开心/难过/生气/惊讶/爱心/可爱/无语）",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "mood": {"type": "string", "description": "心情类别，留空则随机"}
                    },
                },
                "handler": self.handle_kaomoji,
            }
        ]

    async def handle_kaomoji(self, mood: str = "") -> str:
        return self._pick(mood)
