#requires -Version 5.1
<#
Installs and verifies the dependencies for model-anything-3d on Windows:
  * Python 3.10+
  * uv
  * Blender
  * Node.js and pnpm (for the Three.js viewer)
  * MCP for Blender (add-on and server)
  * GPT-Researcher in a managed Python 3.12 virtual environment

Run from the skill folder:
  powershell -ExecutionPolicy Bypass -File scripts\bootstrap.ps1
#>
[CmdletBinding()]
param(
    [switch]$VerifyOnly,
    [switch]$SkipNode,
    [switch]$SkipDeepResearch
)

# Native tools write progress and "already installed" notices to stderr. Windows
# PowerShell 5.1 treats that as an error when ErrorActionPreference is Stop, so
# we use explicit exit-code checks after every installation command instead.
$ErrorActionPreference = "Continue"
# Child Python processes (uvx, mcp-for-blender) may print Unicode status text.
# Windows PowerShell defaults to the legacy code page unless UTF-8 is forced.
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$configDir = Join-Path $HOME ".model-anything-3d"
$configFile = Join-Path $configDir "config.json"
$logDir = Join-Path $configDir "logs"
New-Item -ItemType Directory -Force -Path $configDir, $logDir | Out-Null

function Write-Step([string]$Message) {
    Write-Host ""
    Write-Host "[model-anything-3d] $Message" -ForegroundColor Cyan
}

function Write-Note([string]$Message) {
    Write-Host "  $Message"
}

function Refresh-Path {
    $machine = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $user = [Environment]::GetEnvironmentVariable("Path", "User")
    if ($machine -and $user) { $env:Path = "$machine;$user" }
    elseif ($machine) { $env:Path = $machine }
    elseif ($user) { $env:Path = $user }
}

function Test-Command([string]$Name) {
    return [bool](Get-Command $Name -ErrorAction SilentlyContinue)
}

function Install-WingetPackage([string]$Id, [string]$Label) {
    if ($VerifyOnly) { throw "$Label is missing and -VerifyOnly was requested." }
    if (-not (Test-Command "winget")) {
        throw "winget is not available. Install App Installer from Microsoft Store or install $Label manually."
    }
    Write-Note "Installing $Label with winget ($Id). Windows may ask for permission."
    & winget install --id $Id -e --silent --disable-interactivity --accept-package-agreements --accept-source-agreements 2>&1 |
        ForEach-Object { Write-Host "    $_" }
    $code = $LASTEXITCODE
    Refresh-Path
    if ($code -ne 0) {
        throw "winget could not install $Label (exit $code). Install it manually and rerun this script."
    }
}

function Find-Blender {
    if ($env:BLENDER_EXE -and (Test-Path $env:BLENDER_EXE)) { return $env:BLENDER_EXE }
    $command = Get-Command "blender" -ErrorAction SilentlyContinue
    if ($command) { return $command.Source }
    $roots = @(
        (Join-Path $env:ProgramFiles "Blender Foundation"),
        (Join-Path $env:LOCALAPPDATA "Programs\Blender Foundation")
    )
    $found = @()
    foreach ($root in $roots) {
        if ($root -and (Test-Path $root)) {
            $found += Get-ChildItem $root -Directory -Filter "Blender*" -ErrorAction SilentlyContinue |
                ForEach-Object { Join-Path $_.FullName "blender.exe" }
        }
    }
    $existing = $found | Where-Object { Test-Path $_ }
    if ($existing) { return ($existing | Sort-Object -Descending | Select-Object -First 1) }
    return $null
}

function Get-MajorVersion([string]$VersionText) {
    if ($VersionText -match "(\d+)\.") { return [int]$Matches[1] }
    return 0
}

function Save-Config {
    $config = @{}
    if (Test-Path $configFile) {
        try {
            $existing = Get-Content $configFile -Raw | ConvertFrom-Json
            foreach ($property in $existing.PSObject.Properties) {
                $config[$property.Name] = $property.Value
            }
        } catch {
            Write-Warning "Could not read $configFile; it will be rewritten."
        }
    }
    foreach ($key in $script:ConfigUpdates.Keys) {
        $config[$key] = $script:ConfigUpdates[$key]
    }
    $config | ConvertTo-Json -Depth 5 | Set-Content $configFile -Encoding UTF8
    Write-Host "  Config written: $configFile"
}

$script:ConfigUpdates = @{}

Write-Host ""
Write-Host "model-anything-3d bootstrap for Windows" -ForegroundColor White
Write-Host "Skill folder: $scriptDir"
Write-Host "Config folder: $configDir"
Write-Host ""

# ---------------------------------------------------------------------------
# Python
# ---------------------------------------------------------------------------
Write-Step "Python"
$python = $null
if (Test-Command "python") { $python = (Get-Command "python").Source }
if (-not $python -and (Test-Command "py")) {
    try { $python = (& py -3 -c "import sys; print(sys.executable)" 2>$null).Trim() } catch { $python = $null }
}
if (-not $python) {
    Install-WingetPackage "Python.Python.3.12" "Python 3.12"
    Refresh-Path
    if (Test-Command "python") { $python = (Get-Command "python").Source }
    if (-not $python) { throw "Python was installed but is not on PATH. Open a new terminal and rerun." }
}
$pythonVersion = (& $python --version 2>&1 | Out-String).Trim()
Write-Note "$pythonVersion"
$script:ConfigUpdates["python_exe"] = $python

# ---------------------------------------------------------------------------
# uv
# ---------------------------------------------------------------------------
Write-Step "uv"
$uv = "uv"
if (-not (Test-Command "uv")) {
    Install-WingetPackage "astral-sh.uv" "uv"
    Refresh-Path
    if (-not (Test-Command "uv")) { throw "uv was installed but is not on PATH. Open a new terminal and rerun." }
}
$uvVersion = (& uv --version 2>&1 | Out-String).Trim()
Write-Note $uvVersion

# ---------------------------------------------------------------------------
# Blender
# ---------------------------------------------------------------------------
Write-Step "Blender"
$blender = Find-Blender
if (-not $blender) {
    Install-WingetPackage "BlenderFoundation.Blender" "Blender"
    $blender = Find-Blender
    if (-not $blender) { throw "Blender was installed but was not found. Add it to BLENDER_EXE or PATH." }
}
$blenderVersion = (& $blender --version 2>&1 | Select-Object -First 1 | Out-String).Trim()
Write-Note "$blender  ($blenderVersion)"
$script:ConfigUpdates["blender_exe"] = $blender
$script:ConfigUpdates["blender_addon"] = "blender_mcp"
$script:ConfigUpdates["blender_port"] = 9876

# ---------------------------------------------------------------------------
# Node and pnpm (only needed for the viewer)
# ---------------------------------------------------------------------------
if (-not $SkipNode) {
    Write-Step "Node.js and pnpm"
    $nodeMajor = 0
    if (Test-Command "node") {
        $nodeVersion = (& node --version 2>&1 | Out-String).Trim()
        $nodeMajor = Get-MajorVersion $nodeVersion.TrimStart("v")
        Write-Note "Node $nodeVersion"
    }
    if ($nodeMajor -lt 20) {
        Install-WingetPackage "OpenJS.NodeJS.LTS" "Node.js LTS"
        if (Test-Command "node") {
            Write-Note (("Node " + (& node --version 2>&1 | Out-String).Trim()))
        }
    }
    if (-not (Test-Command "pnpm")) {
        Install-WingetPackage "pnpm.pnpm" "pnpm"
    }
    if (Test-Command "pnpm") {
        Write-Note ("pnpm " + (& pnpm --version 2>&1 | Out-String).Trim())
    } else {
        Write-Warning "pnpm is still unavailable. The viewer build will need it."
    }
}

# ---------------------------------------------------------------------------
# MCP for Blender
# ---------------------------------------------------------------------------
Write-Step "MCP for Blender"
if ($VerifyOnly) {
    Write-Note "Verification mode: skipping the add-on installation."
} else {
    Write-Note "Installing the upstream MCP for Blender package and Blender add-on."
    & uvx --from mcp-for-blender mcp-for-blender install-addon 2>&1 | ForEach-Object { Write-Host "    $_" }
    if ($LASTEXITCODE -ne 0) {
        throw "MCP for Blender installation failed (exit $LASTEXITCODE)."
    }
    # Install the server as a persistent tool too; the skill's bridge uses the add-on socket directly.
    & uv tool install mcp-for-blender 2>&1 | ForEach-Object { Write-Host "    $_" }
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "The MCP server tool could not be installed. The add-on and direct bridge may still work."
    }
}

# ---------------------------------------------------------------------------
# Deep research: GPT-Researcher in an isolated Python 3.12 environment
# ---------------------------------------------------------------------------
if (-not $SkipDeepResearch) {
    Write-Step "Deep research (GPT-Researcher)"
    $researchDir = Join-Path $configDir "research"
    New-Item -ItemType Directory -Force -Path $researchDir | Out-Null
    $venv = Join-Path $researchDir ".venv"
    $researchPython = Join-Path $venv "Scripts\python.exe"
    if (-not (Test-Path $researchPython)) {
        if ($VerifyOnly) { throw "Deep research is missing and -VerifyOnly was requested." }
        Write-Note "Creating a managed Python 3.12 virtual environment."
        & uv venv --python 3.12 $venv 2>&1 | ForEach-Object { Write-Host "    $_" }
        if ($LASTEXITCODE -ne 0) { throw "Could not create the deep-research environment." }
    }
    if (-not (Test-Path $researchPython)) { throw "The deep-research Python was not found at $researchPython." }
    $missing = $true
    & $researchPython -c "import gpt_researcher" 2>$null
    if ($LASTEXITCODE -eq 0) { $missing = $false }
    if ($missing) {
        if ($VerifyOnly) { throw "GPT-Researcher is missing and -VerifyOnly was requested." }
        Write-Note "Installing gpt-researcher with uv (this can take a few minutes)."
        & uv pip install --python $researchPython gpt-researcher ddgs requests beautifulsoup4 2>&1 |
            ForEach-Object { Write-Host "    $_" }
        if ($LASTEXITCODE -ne 0) { throw "Could not install GPT-Researcher." }
    }
    $check = (& $researchPython -c "import gpt_researcher; print('ok')" 2>&1 | Out-String).Trim()
    Write-Note "GPT-Researcher import: $check"
    $script:ConfigUpdates["research_python"] = $researchPython
    $envExample = Join-Path $configDir ".env.example"
    if (-not (Test-Path $envExample)) {
        @"
# Copy this file to .env and fill in the provider you use.
# The skill can still run with your host's built-in web tools if you leave these empty.
OPENAI_API_KEY=
TAVILY_API_KEY=
# Optional:
# RETRIEVER=tavily
# FAST_LLM=openai:gpt-4o-mini
"@ | Set-Content $envExample -Encoding UTF8
    }
    Write-Note "API key template: $envExample"
}

# ---------------------------------------------------------------------------
# Save configuration and summarize
# ---------------------------------------------------------------------------
Write-Step "Save configuration"
Save-Config

Write-Step "Summary"
Write-Note "Python: $python"
Write-Note "Blender: $blender"
Write-Note "uv: $uv"
if (Test-Path $configFile) {
    Write-Note "Config: $configFile"
}
Write-Host ""
Write-Host "Bootstrap finished." -ForegroundColor Green
Write-Host "Next: python scripts\blender_bridge.py ping" -ForegroundColor White
Write-Host ""
