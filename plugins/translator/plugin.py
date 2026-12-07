"""离线快速词典插件 — 中英常用词互译。"""

import re
from typing import Optional

from white_salary.core.plugins.base import Plugin, PluginMeta

DICT_EN_TO_CN = {
    "hello": "你好", "world": "世界", "love": "爱", "happy": "开心",
    "sad": "难过", "good": "好", "bad": "坏", "beautiful": "美丽",
    "cat": "猫", "dog": "狗", "sun": "太阳", "moon": "月亮",
    "water": "水", "fire": "火", "tree": "树", "flower": "花",
    "yes": "是", "no": "否", "thank you": "谢谢", "sorry": "对不起",
    "morning": "早上", "night": "夜晚", "friend": "朋友", "family": "家人",
    "music": "音乐", "book": "书", "coffee": "咖啡", "dream": "梦想",
}
DICT_CN_TO_EN = {v: k for k, v in DICT_EN_TO_CN.items()}


class TranslatorPlugin(Plugin):
    meta = PluginMeta(
        name="translator",
        version="2.0.0",
        description="中英常用词离线快速互译",
        author="WhiteSalary",
        roles=["interceptor", "tool_provider"],
    )

    @staticmethod
    def _translate(text: str) -> str:
        word = (text or "").strip().lower()
        if not word:
            return "请提供要查询的词汇，例如：词典 hello"
        is_cn = any("\u4e00" <= ch <= "\u9fff" for ch in word)
        table = DICT_CN_TO_EN if is_cn else DICT_EN_TO_CN
        if word in table:
            return f"🌐 词典结果：{word} → {table[word]}"
        return f"🌐 离线词典暂未收录「{word}」（当前收录 {len(DICT_EN_TO_CN)} 组常用词）"

    async def on_message(self, text: str, user_id: str = "") -> Optional[str]:
        m = re.match(r"^(?:词典|快译)\s+(.+)$", text.strip())
        if not m:
            return None
        return self._translate(m.group(1))

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_translator",
                "description": "离线查询常用中英文词典互译",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string", "description": "需要互译的中文或英文单词"}
                    },
                    "required": ["text"],
                },
                "handler": self.handle_translate,
            }
        ]

    async def handle_translate(self, text: str = "") -> str:
        return self._translate(text)
