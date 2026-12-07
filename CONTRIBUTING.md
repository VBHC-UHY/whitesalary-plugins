# White Salary 插件开发与贡献指南

本仓库是 **White Salary** 公开社区插件市场的数据源。在线浏览站、在线提交站与本地桌面端控制面板都会读取这里的 `plugins.json` 与 `plugins/<plugin_id>/`。

- 在线浏览市场：https://whitesalary-plugins-view.vercel.app
- 在线提交与审核队列：https://whitesalary-plugins-web.vercel.app
- 主项目仓库：https://github.com/VBHC-UHY/white-salary

---

## 1. 目录结构与命名规范

```text
plugins/<plugin_id>/
├── plugin.py       # 必需，包含继承自 Plugin 的插件类
├── config.json     # 必需，Schema v2 元数据与权限声明
├── assets/...      # 可选，图片/音频/数据文件（须为目录内相对路径）
├── prompts/...     # 可选，提示词或文本资源
└── README.md       # 可选，详细使用说明
```

- `plugin_id` 必须匹配 `^[a-z][a-z0-9_]{0,63}$`（小写字母开头，仅含小写字母、数字和下划线），且 `config.json` 中的 `id` 必须与目录名完全一致。
- 目标运行环境为 **Python 3.10–3.12**，请勿使用 Python 3.11+ 独占特性（如 `tomllib`、`TaskGroup`、`StrEnum`、`datetime.UTC`）。

---

## 2. 最小插件写法与常见模板

所有插件必须继承 `white_salary.core.plugins.base.Plugin` 并定义 `meta = PluginMeta(...)`（无需写旧版 `src.core.plugins.base.BasePlugin`，也不必再写 `Plugin = YourClass`）。

### 2.1 工具提供插件（推荐，不抢答日常聊天）

工具名**强烈推荐加 `plugin_` 前缀**，避免与 White Salary 内置 124 个工具冲突：

```python
"""示例工具插件 — 注册一个供 White Salary 自动调用的工具。"""

from white_salary.core.plugins.base import Plugin, PluginMeta


class GreetDemoPlugin(Plugin):
    meta = PluginMeta(
        name="greet_demo",
        version="1.0.0",
        author="your-name",
        description="向指定对象发送一句问候",
        roles=["tool_provider"],
    )

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_greet_demo",
                "description": "向指定名字发送一句温馨问候",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "target": {"type": "string", "description": "问候对象名称"}
                    },
                },
                "handler": self.handle_greet,
                "side_effect": False,
            }
        ]

    async def handle_greet(self, target: str = "朋友") -> str:
        name = (target or "朋友").strip()
        return f"你好呀，{name}！愿你今天一切顺利。"
```

### 2.2 消息拦截插件（精确关键词触发）

```python
from typing import Optional
from white_salary.core.plugins.base import Plugin, PluginMeta


class PingPlugin(Plugin):
    meta = PluginMeta(
        name="ping_demo",
        version="1.0.0",
        author="your-name",
        description="精确指令快速测试插件状态",
        roles=["interceptor"],
    )

    async def on_message(self, text: str, user_id: str = "") -> Optional[str]:
        if text.strip() in ("测试插件", "ping"):
            return "插件运行正常。"
        return None  # 返回 None 表示不拦截，交还给主对话
```

### 2.3 只观察插件（静默学习/统计）

```python
from typing import Any, Optional
from white_salary.core.plugins.base import Plugin, PluginMeta


class StatsObserverPlugin(Plugin):
    meta = PluginMeta(
        name="stats_observer",
        version="1.0.0",
        author="your-name",
        description="仅观察会话消息计数，不抢答不改写",
        roles=["observer"],
    )

    def __init__(self) -> None:
        super().__init__()
        self._count = 0

    async def on_observe(
        self,
        text: str,
        user_id: str = "",
        metadata: Optional[dict[str, Any]] = None,
    ) -> None:
        if text.strip():
            self._count += 1
```

---

## 3. 运行角色、生命周期与超时规则

| 角色 (`roles`) | 对应方法 | 超时限制 | 用途 |
|----------------|----------|----------|------|
| `tool_provider` | `get_tools()` | 工具默认超时 | 向 `ToolRegistry` 注册工具供 AI 自主调用 |
| `interceptor` | `async on_message(text, user_id="")` | **3 秒** | 命中指令时返回字符串替代主回复，否则返回 `None` |
| `rewriter` | `async on_reply(text)` | **5 秒** | 对 AI 最终回复进行后处理修改 |
| `observer` | `async on_observe(text, user_id="", metadata=None)` | **3 秒** | 只观察消息，不抢答、不改回复、不注册工具 |

生命周期方法：
- `async def on_load(self) -> None`（5 秒超时）：启用或热重载时调用。
- `async def on_unload(self) -> None`：禁用、卸载或热重载前调用，**必须在此释放后台音频、定时任务、连接等资源**。
- `self.get_config(key="", default=None)`：读取当前插件 `config.json` 配置。

> 所有钩子与工具都运行在主进程的 `asyncio` 事件循环中。**禁止同步阻塞（如 `time.sleep()` 或在方法内死等一整首歌放完）**，否则会触发超时并卡顿主聊天链路。

---

## 4. 插件上下文 API（`self.context`）

运行时会自动注入只读安全的 `self.context`，无需也禁止直接导入主程序内部模块：

| 方法 | 返回值 | 说明 |
|------|--------|------|
| `self.context.get_message_context()` | `dict` | 当前消息上下文副本（`platform`、`group_id`、`is_group` 等） |
| `self.context.get_message_context_value(key, default=None)` | `Any` | 读取单个消息上下文字段 |
| `self.context.get_bot_name()` | `str` | 当前角色名 |
| `self.context.get_user_affinity(user_id)` | `float` | 查询用户当前好感度分数 |
| `self.context.get_user_affinity_level(user_id)` | `str` | 查询用户好感度等级名 |
| `self.context.get_current_mood()` | `str` | 获取当前情绪名称 |
| `self.context.get_mood_score()` | `int` | 获取当前心情分值（0–100） |
| `self.context.search_memory(query, limit=5)` | `list[dict]` | 检索长期记忆副本（`[{"content": ..., "time": ...}]`） |

---

## 5. `config.json` Schema v2 规范

```json
{
  "schema_version": 2,
  "id": "example_plugin",
  "name": "example_plugin",
  "cn_name": "示例插件",
  "version": "1.0.0",
  "author": "your-name",
  "description": "一句话说明插件做什么",
  "full_description": "更详细的功能介绍与使用场景",
  "category": "实用工具",
  "keywords": ["示例"],
  "triggers": ["测试插件"],
  "commands": ["测试插件"],
  "features": ["纯本地零权限", "支持工具调用"],
  "usage": "在对话中说「测试插件」即可触发。",
  "changelog": "v1.0.0 - 初始版本",
  "notes": "",
  "roles": ["tool_provider"],
  "platforms": ["all"],
  "permissions": [],
  "requires_service": [],
  "dependencies": {
    "python": []
  },
  "assets": []
}
```

**标准分类（`category`）**：`实用工具`、`娱乐游戏`、`社交互动`、`天气日历`、`翻译语言`、`新闻资讯`、`AI增强`、`音乐音频`、`图片处理`、`自动化`、`群管理`、`其他`。

---

## 6. 静态安全筛查与权限声明清单

PR 提交与本地加载前都会执行 `scripts/validate_plugins.py` 与本地 `sandbox.py` 静态 AST 筛查：

1. **免权限标准库白名单**：`json`、`datetime`、`time`、`random`、`re`、`math`、`hashlib`、`base64`、`collections`、`dataclasses`、`enum`、`typing`、`asyncio`、`logging`、`string`、`itertools`、`functools`、`decimal`、`fractions`、`statistics`、`uuid`、`textwrap`、`unicodedata`、`white_salary.core.plugins.base`。
2. **需在 `permissions` 显式声明的能力**：
   - `network`：`aiohttp`、`httpx`、`requests`、`urllib`、`http`、`socket`、`ftplib`、`smtplib`
   - `filesystem`：`pathlib`、`io`、`tempfile`、`glob`、`shutil`、`csv`、`zipfile`、`tarfile`，以及 `open()`、`write_text()`、`unlink()`、`rename()`、单参数 `Path.replace(target)`（普通字符串 `str.replace(old, new)` 与 `datetime.replace(...)` 无需声明）
   - `database`：`sqlite3`
   - `threads`：`threading`、`concurrent`
   - `extra_imports`：第三方 pip 包（并须同时在 `dependencies.python` 中列明，安装时仅提示用户、不会静默自动安装）
3. **绝对禁止（不可通过声明权限解锁）**：
   - 禁止导入：`os`、`sys`、`subprocess`、`importlib`、`multiprocessing`、`pickle`、`marshal`、`shelve`、`ctypes`、`cffi`、`signal`、`pty`、`fcntl`、`termios`、`resource`、`builtins`、`gc`、`inspect`、`types`、`code`、`codeop`、`runpy`、`webbrowser`、`platform`、`sysconfig`、`atexit`、`traceback`、`linecache`，以及 `white_salary.core.plugins.base` 以外的内部模块。
   - 禁止调用：`eval()`、`exec()`、`compile()`、`__import__()`、`getattr()`、`setattr()`、`delattr()`、`globals()`、`locals()`、`vars()`、`breakpoint()`。
   - 禁止访问：`__class__`、`__globals__`、`__builtins__`、`__subclasses__`、`__bases__`、`__mro__`、`__dict__`、`.system`、`.popen`、`.fork` 等。

> 静态筛查不是沙箱，只用于拦截常见高危写法并公开透明地向用户提示权限；所有第三方插件下载后默认禁用，需用户确认后再启用。

---

## 7. 专项说明：音乐播放与后台长驻任务插件

若希望开发**本地/在线放歌、白噪音**等音频类插件，请特别注意以下四点：

1. **关于 `ctypes` 与音频库选型**：
   - 插件自身源码绝对不能 `import ctypes`。
   - 静态筛查只扫插件源码、不扫第三方库内部，因此声明 `permissions: ["extra_imports"]` 后可导入第三方音频包。但**不推荐 `python-vlc`**（要求用户另装位数匹配的 VLC 桌面软件，门槛高易报错）；**更推荐 `pygame.mixer`（或 `miniaudio`）**，仅需 `pip install pygame` 即可非阻塞播放，自带暂停、恢复、停歌、音量控制。
2. **必须非阻塞返回**：工具或钩子收到“播放”请求后，启动后台播放并在毫秒级返回文字，绝不可同步阻塞等待整首歌播完（会触发 3~5 秒超时并卡住主程序）。
3. **必须在 `on_unload()` 里停歌**：确保用户在控制面板禁用或卸载插件时，背景音乐立即停止，不残留幽灵声音。
4. **平台标注**：本机喇叭出声类插件建议在 `config.json` 与工具定义中标注 `"platforms": ["desktop"]`。

完整非阻塞骨架示例（需在 `config.json` 声明 `"permissions": ["extra_imports", "filesystem"]` 与 `"dependencies": {"python": ["pygame"]}`）：

```python
from pathlib import Path
from white_salary.core.plugins.base import Plugin, PluginMeta


class LocalMusicPlugin(Plugin):
    meta = PluginMeta(
        name="local_music",
        version="1.0.0",
        author="your-name",
        description="使用 pygame.mixer 非阻塞播放本地音乐",
        roles=["tool_provider"],
    )

    def __init__(self) -> None:
        super().__init__()
        self._mixer = None

    async def on_load(self) -> None:
        import pygame
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        self._mixer = pygame.mixer

    async def on_unload(self) -> None:
        if self._mixer and self._mixer.get_init():
            self._mixer.music.stop()
            self._mixer.music.unload()

    def get_tools(self) -> list[dict]:
        return [
            {
                "name": "plugin_music_play",
                "description": "播放本地音频文件（mp3/wav/ogg）",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "音频文件路径"},
                        "volume": {"type": "number", "description": "音量 0.0~1.0"},
                    },
                    "required": ["file_path"],
                },
                "platforms": ["desktop"],
                "handler": self.handle_play,
            },
            {
                "name": "plugin_music_stop",
                "description": "停止当前音乐播放",
                "parameters": {"type": "object", "properties": {}},
                "platforms": ["desktop"],
                "handler": self.handle_stop,
            },
        ]

    async def handle_play(self, file_path: str = "", volume: float = 0.5) -> str:
        if not self._mixer:
            return "请先安装 pygame。"
        p = Path(file_path.strip())
        if not p.is_file():
            return f"找不到文件：{p}"
        self._mixer.music.load(str(p))
        self._mixer.music.set_volume(max(0.0, min(1.0, float(volume))))
        self._mixer.music.play()
        return f"开始播放：{p.name}"

    async def handle_stop(self) -> str:
        if self._mixer and self._mixer.get_init():
            self._mixer.music.stop()
        return "已停止播放。"
```

---

## 8. 常见踩坑与提交前自检清单

- **Windows 中文 `strftime` 坑**：禁止在 `strftime()` 中写中文（如 `%Y年%m月%d日`），请改用 `f"{now.year}年{now.month:02d}月{now.day:02d}日"`。
- **不要调用 `re.compile()`**：会命中 `compile` 关键字拦截，请直接用 `re.search()` / `re.match()`。
- **本地验证命令**：在总仓根目录运行 `python scripts/validate_plugins.py`，确保输出 `全部校验通过`。
- **提交方式**：
  1. 在线提交站：https://whitesalary-plugins-web.vercel.app （自动建分支发起审核 PR）
  2. 直接提交 GitHub PR 到 `plugins/<plugin_id>/`
  3. 维护者人工复核源码并合并后，GitHub Actions 会自动重建 `plugins.json` 与 `README.md`，约 1 分钟同步到浏览站与本地控制面板。
