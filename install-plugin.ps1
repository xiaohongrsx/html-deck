#Requires -Version 5.1
<#
.SYNOPSIS
  一键安装 html-deck Antigravity 插件（v0.4.0）并链接 CLI 命令。
.DESCRIPTION
  将仓库内的 plugin/ 目录复制到 ~/.gemini/config/plugins/html-deck/，
  检查 Node.js >= 22，并尝试执行 npm link 注册全局 html-deck 命令。
#>
param(
    [switch]$SkipNpmLink
)

$ErrorActionPreference = "Stop"

$RepoRoot = $PSScriptRoot
$PluginSrc = Join-Path $RepoRoot "plugin"
$PluginManifest = Join-Path $PluginSrc "plugin.json"
$PluginsRoot = Join-Path $HOME ".gemini\config\plugins"
$PluginDst = Join-Path $PluginsRoot "html-deck"

if (-not (Test-Path $PluginManifest)) {
    Write-Error "未找到插件清单：$PluginManifest。请在 html-deck 仓库根目录运行本脚本。"
    exit 1
}

$manifest = Get-Content -LiteralPath $PluginManifest -Raw -Encoding UTF8 | ConvertFrom-Json
$pluginVersion = if ($manifest.version) { $manifest.version } else { "0.4.0" }

Write-Host ""
Write-Host "=== html-deck Antigravity 插件安装器 (v$pluginVersion) ===" -ForegroundColor Cyan

# 1. 检查 Node.js >= 22
$nodeOk = $false
$nodeCmd = Get-Command node -ErrorAction SilentlyContinue
if (-not $nodeCmd) {
    Write-Warning "未检测到 Node.js。html-deck 运行需要 Node.js >= 22，请前往 https://nodejs.org/ 安装。"
} else {
    $nodeVerText = (& node --version 2>$null).Trim()
    if ($nodeVerText -match '^v(\d+)') {
        $major = [int]$Matches[1]
        if ($major -lt 22) {
            Write-Warning "当前 Node.js 版本为 $nodeVerText，低于 html-deck 要求的 >= 22（可能无法运行 build/check/export）。"
        } else {
            $nodeOk = $true
            Write-Host "[OK] Node.js $nodeVerText" -ForegroundColor Green
        }
    } else {
        Write-Warning "无法解析 Node.js 版本（$nodeVerText），请确认已安装 Node.js >= 22。"
    }
}

# 2. 复制 plugin/ 到 ~/.gemini/config/plugins/html-deck/
if (-not (Test-Path $PluginsRoot)) {
    New-Item -ItemType Directory -Path $PluginsRoot -Force | Out-Null
}
if (Test-Path $PluginDst) {
    Remove-Item -LiteralPath $PluginDst -Recurse -Force
}
Copy-Item -LiteralPath $PluginSrc -Destination $PluginDst -Recurse -Force

if (-not (Test-Path (Join-Path $PluginDst "plugin.json"))) {
    Write-Error "插件复制校验失败：未在 $PluginDst 中找到 plugin.json。"
    exit 1
}
Write-Host "[OK] 插件已安装到：$PluginDst" -ForegroundColor Green

# 3. 注册全局 html-deck 命令（npm link）
$linked = $false
if (-not $SkipNpmLink) {
    $npmCmd = Get-Command npm -ErrorAction SilentlyContinue
    if ($npmCmd -and $nodeOk) {
        Write-Host "[..] 正在执行 npm link 注册全局 html-deck 命令..." -ForegroundColor Cyan
        Push-Location $RepoRoot
        try {
            & npm link
            if ($LASTEXITCODE -eq 0) {
                $linked = $true
                Write-Host "[OK] 全局命令 html-deck 已就绪。" -ForegroundColor Green
            } else {
                Write-Warning "npm link 返回退出码 $LASTEXITCODE，请稍后在仓库根目录手动执行：npm link"
            }
        } catch {
            Write-Warning "npm link 执行失败：$($_.Exception.Message)。请稍后在仓库根目录手动执行：npm link"
        } finally {
            Pop-Location
        }
    } elseif (-not $npmCmd) {
        Write-Warning "未检测到 npm，跳过 npm link。安装 Node.js >= 22 后请在仓库根目录执行：npm link"
    } else {
        Write-Warning "由于 Node.js 版本低于 22，已跳过 npm link。升级 Node.js 后请在仓库根目录执行：npm link"
    }
} else {
    Write-Host "[--] 已按参数跳过 npm link。如需注册全局命令，请在仓库根目录执行：npm link" -ForegroundColor Yellow
}

# 4. 完成指引
Write-Host ""
Write-Host "安装完成！接下来的步骤：" -ForegroundColor Cyan
if (-not $linked) {
    Write-Host "  1. 在仓库根目录执行 npm link，并运行 html-deck version 确认 CLI 可用。"
    Write-Host "  2. 重启 Antigravity，并在插件管理（Plugins Manager）中启用 html-deck。"
} else {
    Write-Host "  1. 运行 html-deck version 确认 CLI 可用（新开终端生效）。"
    Write-Host "  2. 重启 Antigravity，并在插件管理（Plugins Manager）中启用 html-deck。"
}
Write-Host ""
