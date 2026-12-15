#requires -Version 5.1
<#
model-anything-3d installer for Windows.

It copies the English skill into every detected agent skill folder and runs the
dependency bootstrap. Detected folders:

  ~/.dsh/skills
  ~/.claude/skills
  ~/.codex/skills
  ~/.opencode/skills
  ~/.config/opencode/skills

Usage:
  powershell -ExecutionPolicy Bypass -File install.ps1
  powershell -ExecutionPolicy Bypass -File install.ps1 -SkipDependencies
#>
[CmdletBinding()]
param(
    [switch]$SkipDependencies,
    [switch]$Spanish
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$sourceSkill = Join-Path $repoRoot "skill\model-anything-3d"
if (-not (Test-Path $sourceSkill)) {
    throw "Skill folder not found: $sourceSkill"
}

$targets = @()
$known = @(
    @{ Base = (Join-Path $HOME ".dsh"); Sub = "skills" },
    @{ Base = (Join-Path $HOME ".claude"); Sub = "skills" },
    @{ Base = (Join-Path $HOME ".codex"); Sub = "skills" },
    @{ Base = (Join-Path $HOME ".opencode"); Sub = "skills" },
    @{ Base = (Join-Path $HOME ".config\opencode"); Sub = "skills" }
)
foreach ($entry in $known) {
    if (Test-Path $entry.Base) {
        $dir = Join-Path $entry.Base $entry.Sub
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
        $targets += $dir
    }
}
$targets = $targets | Select-Object -Unique

if (-not $targets) {
    throw "No agent skill folder was detected. Copy the folder 'skill\model-anything-3d' into your agent's skills directory and run scripts\bootstrap.ps1."
}

Write-Host ""
Write-Host "model-anything-3d installer" -ForegroundColor White
Write-Host "Source: $sourceSkill"
Write-Host ""

foreach ($target in $targets) {
    $destination = Join-Path $target "model-anything-3d"
    if (Test-Path $destination) {
        Remove-Item -Recurse -Force $destination
    }
    Copy-Item -Path $sourceSkill -Destination $destination -Recurse -Force
    Write-Host "  Installed English skill: $destination" -ForegroundColor Green

    if ($Spanish) {
        $spanishSource = Join-Path $repoRoot "skill\es\modelar-cualquier-cosa-3d"
        $spanishDestination = Join-Path $target "modelar-cualquier-cosa-3d"
        if (Test-Path $spanishSource) {
            if (Test-Path $spanishDestination) { Remove-Item -Recurse -Force $spanishDestination }
            Copy-Item -Path $spanishSource -Destination $spanishDestination -Recurse -Force
            Write-Host "  Installed Spanish skill: $spanishDestination" -ForegroundColor Green
        } else {
            Write-Warning "Spanish skill folder not found: $spanishSource"
        }
    }
}

if (-not $SkipDependencies) {
    Write-Host ""
    Write-Host "Running dependency bootstrap..." -ForegroundColor Cyan
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $sourceSkill "scripts\bootstrap.ps1")
    if ($LASTEXITCODE -ne 0) {
        throw "Dependency bootstrap failed with exit code $LASTEXITCODE."
    }
} else {
    Write-Host ""
    Write-Host "Dependencies skipped. Run scripts\bootstrap.ps1 from the installed skill when you are ready." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Done. Restart your agent app so it discovers the new skill." -ForegroundColor Green
Write-Host "Then ask, for example:  I want an iPhone 18." -ForegroundColor White
Write-Host ""
