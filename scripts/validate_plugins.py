#!/usr/bin/env python3
"""
White Salary 插件市场仓库静态校验脚本（供本地与 GitHub Actions 共用）。

检查项：
1. 每个 plugins/<id>/ 必须包含合法 plugin.py 与 config.json，ID 符合 ^[a-z][a-z0-9_]{0,63}$；
2. 每个 plugin.py 必须通过 Python 语法解析、静态风险筛查（与白本地 sandbox.py 一致），且定义 Plugin 子类；
3. config.json 必填字段完整，assets 路径无穿越；
4. developers.json 绝不包含 password_hash 或 tokens 等敏感凭据字段。
"""
from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
PLUGINS_DIR = ROOT / "plugins"
DEV_FILE = ROOT / "developers.json"

PLUGIN_ID_RE = re.compile(r"^[a-z][a-z0-9_]{0,63}$")
ALLOWED_MODULES = {
    "json", "datetime", "time", "random", "re", "math",
    "hashlib", "base64", "collections", "dataclasses",
    "enum", "typing", "asyncio", "logging", "string",
    "itertools", "functools", "decimal", "fractions",
    "statistics", "uuid", "textwrap", "unicodedata",
    "white_salary.core.plugins.base",
}
BLOCKED_MODULES = {
    "os", "sys", "subprocess", "importlib", "multiprocessing",
    "pickle", "marshal", "shelve", "ctypes", "cffi",
    "signal", "pty", "fcntl", "termios", "resource",
    "builtins", "gc", "inspect", "types", "code", "codeop",
    "runpy", "webbrowser", "platform", "sysconfig",
    "atexit", "traceback", "linecache",
}
PERMISSION_MODULES = {
    "network": {"aiohttp", "httpx", "requests", "urllib", "http", "socket", "ftplib", "smtplib"},
    "filesystem": {"pathlib", "io", "tempfile", "glob", "shutil", "csv", "zipfile", "tarfile"},
    "database": {"sqlite3"},
    "threads": {"threading", "concurrent"},
}
ALWAYS_BLOCKED_CALLS = {
    "eval", "exec", "compile", "__import__",
    "getattr", "setattr", "delattr",
    "globals", "locals", "vars", "breakpoint",
}
FILESYSTEM_CALLS = {
    "open", "write_text", "write_bytes", "unlink", "rmdir", "rename",
    "mkdir", "rmtree", "move", "copy", "copy2", "copytree",
}
BLOCKED_ATTRS = {
    "system", "popen", "fork", "forkpty", "execv", "execve", "execl", "execle", "execlp", "execvp",
    "spawnv", "spawnve", "spawnl", "spawnle", "_os", "_sys", "_socket", "_subprocess", "_thread", "_io",
    "__class__", "__globals__", "__builtins__", "__subclasses__", "__code__", "__closure__", "__func__",
    "__self__", "__bases__", "__mro__", "__getattribute__", "__reduce__", "__reduce_ex__", "__loader__",
    "__spec__", "__import__", "__dict__",
}


def check_ast_safety(code: str, permissions: set[str]) -> tuple[list[str], bool]:
    issues: list[str] = []
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return [f"语法错误: {exc.msg} (line {exc.lineno})"], False

    has_plugin_subclass = False

    class Visitor(ast.NodeVisitor):
        def _check_mod(self, mod: str) -> None:
            root = mod.split(".", 1)[0]
            if mod.startswith("white_salary.") and mod != "white_salary.core.plugins.base":
                issues.append(f"禁止导入内部模块: {mod}")
                return
            if root in BLOCKED_MODULES:
                issues.append(f"禁止导入模块: {mod}")
                return
            for perm, mods in PERMISSION_MODULES.items():
                if root in mods:
                    if perm not in permissions:
                        issues.append(f"导入 {mod} 需要在 config.json 声明权限: {perm}")
                    return
            if root in ALLOWED_MODULES or mod in ALLOWED_MODULES:
                return
            if "extra_imports" not in permissions:
                issues.append(f"导入第三方模块 {mod} 需要声明权限: extra_imports")

        def visit_Import(self, node: ast.Import) -> None:
            for a in node.names:
                self._check_mod(a.name)
            self.generic_visit(node)

        def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
            if node.level == 0 and node.module:
                self._check_mod(node.module)
            self.generic_visit(node)

        def visit_ClassDef(self, node: ast.ClassDef) -> None:
            nonlocal has_plugin_subclass
            for base in node.bases:
                if (isinstance(base, ast.Name) and base.id == "Plugin") or (
                    isinstance(base, ast.Attribute) and base.attr == "Plugin"
                ):
                    has_plugin_subclass = True
            self.generic_visit(node)

        def visit_Attribute(self, node: ast.Attribute) -> None:
            if node.attr in BLOCKED_ATTRS:
                issues.append(f"禁止访问属性: {node.attr}")
            self.generic_visit(node)

        def visit_Call(self, node: ast.Call) -> None:
            name = ""
            is_attr = False
            if isinstance(node.func, ast.Name):
                name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                name = node.func.attr
                is_attr = True
            if name in ALWAYS_BLOCKED_CALLS:
                issues.append(f"禁止的动态执行: {name}()")
            elif name in FILESYSTEM_CALLS and "filesystem" not in permissions:
                issues.append(f"调用 {name}() 需要声明权限: filesystem")
            elif (
                name == "replace"
                and "filesystem" not in permissions
                and ((not is_attr) or (len(node.args) == 1 and not node.keywords))
            ):
                issues.append("调用 replace() 需要声明权限: filesystem")
            elif name in BLOCKED_ATTRS:
                issues.append(f"禁止的系统调用: {name}()")
            if (
                name == "strftime"
                and node.args
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)
                and any(ord(ch) > 127 for ch in node.args[0].value)
            ):
                issues.append("strftime() 格式串不能含非 ASCII 字符（Windows 本地化会报错），请用 f-string 拼接年月日")
            self.generic_visit(node)

    Visitor().visit(tree)
    return list(dict.fromkeys(issues)), has_plugin_subclass


def main() -> int:
    errors: list[str] = []

    if DEV_FILE.exists():
        try:
            dev_data = json.loads(DEV_FILE.read_text(encoding="utf-8"))
            if "tokens" in dev_data:
                errors.append("developers.json 严禁包含 tokens 字段（公开仓库隐私泄露风险）")
            for uname, info in (dev_data.get("developers") or {}).items():
                if isinstance(info, dict) and ("password_hash" in info or "password" in info or "token" in info):
                    errors.append(f"developers.json 用户 {uname} 包含敏感密码/令牌字段")
        except Exception as exc:
            errors.append(f"developers.json 解析失败: {exc}")

    checked = 0
    for pdir in sorted(PLUGINS_DIR.iterdir()):
        if not pdir.is_dir() or pdir.name.startswith("."):
            continue
        checked += 1
        pid = pdir.name
        if not PLUGIN_ID_RE.fullmatch(pid):
            errors.append(f"[{pid}] 插件目录 ID 不符合规范 ^[a-z][a-z0-9_]{{0,63}}$")
        py_file = pdir / "plugin.py"
        cfg_file = pdir / "config.json"
        if not py_file.is_file():
            errors.append(f"[{pid}] 缺少 plugin.py")
            continue
        if not cfg_file.is_file():
            errors.append(f"[{pid}] 缺少 config.json")
            continue

        try:
            cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"[{pid}] config.json JSON 格式错误: {exc}")
            continue

        for req in ("id", "cn_name", "version", "author", "description"):
            if not str(cfg.get(req) or "").strip():
                errors.append(f"[{pid}] config.json 缺少必填字段: {req}")
        if cfg.get("id") != pid:
            errors.append(f"[{pid}] config.json 中的 id ({cfg.get('id')}) 与目录名不一致")

        for asset in cfg.get("assets") or []:
            rel = str(asset).replace("\\", "/")
            pp = PurePosixPath(rel)
            if rel.startswith("/") or pp.is_absolute() or ".." in pp.parts:
                errors.append(f"[{pid}] 不安全的资源路径: {asset}")

        perms = {str(x).strip().lower() for x in (cfg.get("permissions") or [])}
        code = py_file.read_text(encoding="utf-8")
        issues, has_sub = check_ast_safety(code, perms)
        if not has_sub:
            errors.append(f"[{pid}] plugin.py 未继承 white_salary.core.plugins.base.Plugin")
        for iss in issues:
            errors.append(f"[{pid}] 安全筛查未通过: {iss}")
        if not issues and has_sub:
            print(f"  OK  {pid:16s} v{cfg.get('version')} ({cfg.get('category')}) perms={sorted(perms)}")

    if errors:
        print("\n校验失败：")
        for err in errors:
            print("  FAIL", err)
        return 1
    print(f"\n全部校验通过：共检查 {checked} 个插件 + developers.json 安全核验")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
