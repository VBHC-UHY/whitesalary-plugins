# 🏠 WhiteSalary 插件市场

![插件数量](https://img.shields.io/badge/插件数量-13-blue)
![市场索引](https://img.shields.io/badge/schema-v2-green)
![许可证](https://img.shields.io/badge/license-MIT-yellow)

这是 White Salary 的公开插件仓库。桌面端插件市场、浏览器展示市场和浏览器提交市场都会读取这里的数据。

## 🍃 可用插件

| 插件名称 | 描述 | 角色 | 平台 | 版本 | 作者 | 分类 |
|---------|------|------|------|------|------|------|
| ☀️ 倒数计时 | 计算距离指定日期还有多少天或已过去多少天 | 抢答/拦截 / 提供工具 | all | 2.0.0 | WhiteSalary | 天气日历 |
| 🎮 名言与毒鸡汤 | 随机生成励志名言、反转毒鸡汤或经典名人语录 | 抢答/拦截 / 提供工具 | all | 2.0.0 | WhiteSalary | 娱乐游戏 |
| 🎮 多面骰子 | 支持 TRPG 表达式（如 2d20、3d6）和中文表述的趣味掷骰插件 | 抢答/拦截 / 提供工具 | all | 2.0.0 | WhiteSalary | 娱乐游戏 |
| 🔧 安全计算器 | 无 eval 的纯本地数学算式计算器，支持四则运算、括号、取模与幂运算 | 抢答/拦截 / 提供工具 | all | 2.0.0 | WhiteSalary | 实用工具 |
| ☀️ 实时天气查询 | 通过免费 wttr.in 接口查询全国各地实时天气、体感温度、湿度与风速 | 抢答/拦截 / 提供工具 | all | 2.0.0 | WhiteSalary | 天气日历 |
| 💬 彩虹屁生成 | 花式夸人彩虹屁生成器，支持指定夸奖对象 | 抢答/拦截 / 提供工具 | all | 2.0.0 | WhiteSalary | 社交互动 |
| 🔧 摸鱼日历 | 打工人专属摸鱼日历：汇报今天周几、本周进度条及距周末天数 | 抢答/拦截 / 提供工具 | all | 2.0.0 | WhiteSalary | 实用工具 |
| 🎮 星座运势 | 查询十二星座今日综合/爱情/事业/财富运势与幸运物 | 抢答/拦截 / 提供工具 | all | 2.0.0 | WhiteSalary | 娱乐游戏 |
| 🎮 每日运势 | 每天按用户与日期生成专属运势预测（同一天结果固定），含爱情/财运/事业/健康 | 抢答/拦截 / 提供工具 | all | 2.0.0 | WhiteSalary | 娱乐游戏 |
| 🌐 离线快速词典 | 内置常用词汇的中英离线快速互译小词典 | 抢答/拦截 / 提供工具 | all | 2.0.0 | WhiteSalary | 翻译语言 |
| ☀️ 离线趣味天气示例 | 零权限离线趣味天气演示插件（适合做新版 Plugin 开发参考模板） | 抢答/拦截 / 提供工具 | all | 2.0.0 | WhiteSalary | 天气日历 |
| 🔧 随机选择 | 选择困难症救星：从多个选项里随机帮你拍板做决定 | 抢答/拦截 / 提供工具 | all | 2.0.0 | WhiteSalary | 实用工具 |
| 💬 颜文字生成 | 按心情随机生成可爱、开心、难过、生气、惊讶、爱心、无语等颜文字 | 抢答/拦截 / 提供工具 | all | 2.0.0 | WhiteSalary | 社交互动 |

## 📦 分类统计

- ☀️ **天气日历**: 3 个插件
- 🎮 **娱乐游戏**: 4 个插件
- 🔧 **实用工具**: 3 个插件
- 💬 **社交互动**: 2 个插件
- 🌐 **翻译语言**: 1 个插件

## 🔌 插件目录结构

```text
plugins/<插件ID>/
├── plugin.py       # 主代码
├── config.json     # 插件元数据
├── assets/...      # 可选，图片/模型/音频等资源
├── prompts/...     # 可选，提示词或文本资源
└── README.md       # 可选，插件说明
```

## 🧩 schema v2 元数据

`config.json` 推荐写这些字段：

```json
{
  "schema_version": 2,
  "id": "example_plugin",
  "name": "example_plugin",
  "cn_name": "示例插件",
  "version": "1.0.0",
  "author": "your-name",
  "description": "一句话说明插件做什么",
  "category": "实用工具",
  "roles": ["tool_provider"],
  "platforms": ["qq", "desktop"],
  "permissions": ["owner"],
  "requires_service": ["napcat"],
  "dependencies": {
    "python": ["httpx"]
  },
  "assets": ["assets/icon.png"]
}
```

角色说明：

- `interceptor`: 可通过 `on_message()` 抢答或拦截消息。
- `rewriter`: 可通过 `on_reply()` 改写 AI 最终回复。
- `tool_provider`: 可通过 `get_tools()` 注册工具给 ToolRegistry。
- `observer`: 只通过 `on_observe()` 观察/学习，不抢答、不改写、不注册工具。

旧插件不写 `roles` 也能继续运行，会按 `interceptor + rewriter + tool_provider` 兼容。

## 🚀 提交插件

1. 在线提交：打开 [插件提交页面](https://whitesalary-plugins-web.vercel.app)。
2. 本地同步：在 White Salary WebUI 的插件市场里使用本地同步功能。
3. Pull Request：按 `CONTRIBUTING.md` 的目录结构提交到本仓库。

## ⚠️ 安全边界

- 资源路径只能写插件目录内部的相对路径，不能使用绝对路径或 `..`。
- 权限、依赖服务、Python 依赖会用于加载前静态筛查与安装前提示；插件检查不是沙箱，启用第三方插件会在本机执行对应 Python 代码，请先审阅源码再启用。
- 插件代码应避免私自读取隐私数据、控制账号或执行高风险操作。

## 📜 许可证

MIT License - 详见 [LICENSE](LICENSE)

---

*最后更新：2026-12-07 13:54*
