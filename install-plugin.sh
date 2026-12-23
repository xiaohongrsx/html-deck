#!/usr/bin/env bash
set -euo pipefail

# 一键安装 html-deck Antigravity 插件（v0.3.0）并链接 CLI 命令。
# 用法：bash ./install-plugin.sh [--skip-link]

SKIP_NPM_LINK=0
for arg in "$@"; do
  case "$arg" in
    --skip-link|--no-link)
      SKIP_NPM_LINK=1
      ;;
    -h|--help)
      echo "用法：bash ./install-plugin.sh [--skip-link]"
      echo "  将 plugin/ 复制到 ~/.gemini/config/plugins/html-deck/，检查 Node >= 22 并运行 npm link。"
      exit 0
      ;;
    *)
      echo "未知参数：$arg（支持 --skip-link / -h）" >&2
      exit 1
      ;;
  esac
done

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLUGIN_SRC="$REPO_ROOT/plugin"
PLUGIN_MANIFEST="$PLUGIN_SRC/plugin.json"
PLUGINS_ROOT="$HOME/.gemini/config/plugins"
PLUGIN_DST="$PLUGINS_ROOT/html-deck"

if [ ! -f "$PLUGIN_MANIFEST" ]; then
  echo "错误：未找到插件清单 $PLUGIN_MANIFEST，请在 html-deck 仓库根目录运行本脚本。" >&2
  exit 1
fi

PLUGIN_VERSION="$(sed -n 's/.*"version"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$PLUGIN_MANIFEST" | head -n 1)"
PLUGIN_VERSION="${PLUGIN_VERSION:-0.3.0}"

echo ""
echo "=== html-deck Antigravity 插件安装器 (v${PLUGIN_VERSION}) ==="

# 1. 检查 Node.js >= 22
NODE_OK=0
if ! command -v node >/dev/null 2>&1; then
  echo "[WARN] 未检测到 Node.js。html-deck 运行需要 Node.js >= 22，请前往 https://nodejs.org/ 安装。" >&2
else
  NODE_VER="$(node --version 2>/dev/null || true)"
  NODE_MAJOR="$(printf '%s' "$NODE_VER" | sed -E 's/^v([0-9]+).*/\1/')"
  if [ -n "$NODE_MAJOR" ] && [ "$NODE_MAJOR" -ge 22 ] 2>/dev/null; then
    NODE_OK=1
    echo "[OK] Node.js ${NODE_VER}"
  else
    echo "[WARN] 当前 Node.js 版本为 ${NODE_VER:-unknown}，低于 html-deck 要求的 >= 22（可能无法运行 build/check/export）。" >&2
  fi
fi

# 2. 复制 plugin/ 到 ~/.gemini/config/plugins/html-deck/
mkdir -p "$PLUGINS_ROOT"
rm -rf "$PLUGIN_DST"
cp -R "$PLUGIN_SRC" "$PLUGIN_DST"

if [ ! -f "$PLUGIN_DST/plugin.json" ]; then
  echo "错误：插件复制校验失败，未在 $PLUGIN_DST 中找到 plugin.json。" >&2
  exit 1
fi
echo "[OK] 插件已安装到：$PLUGIN_DST"

# 3. 注册全局 html-deck 命令（npm link）
LINKED=0
if [ "$SKIP_NPM_LINK" -eq 0 ]; then
  if command -v npm >/dev/null 2>&1 && [ "$NODE_OK" -eq 1 ]; then
    echo "[..] 正在执行 npm link 注册全局 html-deck 命令..."
    if (cd "$REPO_ROOT" && npm link); then
      LINKED=1
      echo "[OK] 全局命令 html-deck 已就绪。"
    else
      echo "[WARN] npm link 未自动完成，请在仓库根目录手动执行：npm link（若遇全局目录权限问题，可配置 npm prefix 或加 sudo）。" >&2
    fi
  elif ! command -v npm >/dev/null 2>&1; then
    echo "[WARN] 未检测到 npm，跳过 npm link。安装 Node.js >= 22 后请在仓库根目录执行：npm link" >&2
  else
    echo "[WARN] 由于 Node.js 版本低于 22，已跳过 npm link。升级 Node.js 后请在仓库根目录执行：npm link" >&2
  fi
else
  echo "[--] 已按参数跳过 npm link。如需注册全局命令，请在仓库根目录执行：npm link"
fi

# 4. 完成指引
echo ""
echo "安装完成！接下来的步骤："
if [ "$LINKED" -eq 0 ]; then
  echo "  1. 在仓库根目录执行 npm link，并运行 html-deck version 确认 CLI 可用。"
  echo "  2. 重启 Antigravity，并在插件管理（Plugins Manager）中启用 html-deck。"
else
  echo "  1. 运行 html-deck version 确认 CLI 可用（新开终端生效）。"
  echo "  2. 重启 Antigravity，并在插件管理（Plugins Manager）中启用 html-deck。"
fi
echo ""
