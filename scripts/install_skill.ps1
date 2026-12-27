<#
.SYNOPSIS
    将 wechat-persona-guard Skill 安装到 Antigravity 的 workspace 或 global skills 目录。
.DESCRIPTION
    仅执行目录复制操作，绝不修改 PowerShell $PROFILE 或任何终端属性设置。
    默认自动排除 config.local.json、*.local.json、media_*.png 与 __pycache__。
.EXAMPLE
    .\scripts\install_skill.ps1 -Scope workspace
    .\scripts\install_skill.ps1 -Scope global
    .\scripts\install_skill.ps1 -Scope workspace -TargetRoot "D:\my-project"
#>
[CmdletBinding()]
param(
    [ValidateSet("workspace", "global")]
    [string]$Scope = "workspace",

    [string]$TargetRoot = (Get-Location).Path,

    [switch]$Force
)

$ErrorActionPreference = "Stop"

$SkillName = "wechat-persona-guard"
$SourceDir = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

if ($Scope -eq "global") {
    $DestDir = Join-Path $HOME ".gemini\config\skills\$SkillName"
} else {
    $DestDir = Join-Path $TargetRoot ".agents\skills\$SkillName"
}

Write-Host "源目录: $SourceDir"
Write-Host "目标目录: $DestDir"

if (Test-Path $DestDir) {
    if (-not $Force) {
        throw "目标目录已存在: $DestDir 。如需覆盖请添加 -Force 参数。"
    }
    Remove-Item -Path $DestDir -Recurse -Force
}

New-Item -ItemType Directory -Path $DestDir -Force | Out-Null

$ExcludeNames = @(".git", "__pycache__", ".venv", "venv", "logs", "screenshots", "tmp", ".vscode")
Get-ChildItem -Path $SourceDir -Recurse -Force | ForEach-Object {
    $RelPath = $_.FullName.Substring($SourceDir.Length).TrimStart('\', '/')
    if ([string]::IsNullOrWhiteSpace($RelPath)) { return }

    $Parts = $RelPath -split '[\\/]'
    foreach ($Part in $Parts) {
        if ($ExcludeNames -contains $Part) { return }
    }
    if ($_.Name -like "*.local.json" -or $_.Name -like "media_*.png" -or $_.Name -like "*.log") {
        return
    }

    $TargetPath = Join-Path $DestDir $RelPath
    if ($_.PSIsContainer) {
        New-Item -ItemType Directory -Path $TargetPath -Force | Out-Null
    } else {
        $Parent = Split-Path -Parent $TargetPath
        if (-not (Test-Path $Parent)) {
            New-Item -ItemType Directory -Path $Parent -Force | Out-Null
        }
        Copy-Item -Path $_.FullName -Destination $TargetPath -Force
    }
}

Write-Host "[OK] Skill '$SkillName' 已安装到: $DestDir" -ForegroundColor Green
Write-Host "提示: 请在目标目录按需创建 config\config.local.json，并通过 python scripts\validate_config.py 校验。"
