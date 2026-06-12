[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = "High")]
param(
    [ValidateSet("codex", "copilot", "gemini", "claude", "cursor", "opencode", "all")]
    [string]$Platform = "all",

    [ValidateSet("user", "project")]
    [string]$Scope = "user",

    [string]$Target,
    [string]$Source,

    [ValidateSet("symlink", "copy", "junction")]
    [string]$Mode = "symlink",

    [switch]$DryRun,
    [switch]$Force,
    [switch]$Verify
)

$ErrorActionPreference = "Stop"

if (-not $Source) {
    $Source = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
} else {
    $Source = (Resolve-Path $Source).Path
}
if (-not (Test-Path (Join-Path $Source "SKILL.md") -PathType Leaf)) {
    throw "SKILL.md not found in $Source"
}

if ($Scope -eq "project") {
    if (-not $Target) {
        throw "-Target is required when -Scope project is used."
    }
    $Base = [System.IO.Path]::GetFullPath($Target)
} else {
    $Base = $HOME
}

$Platforms = if ($Platform -eq "all") {
    @("codex", "copilot", "gemini", "claude")
} else {
    @($Platform)
}

function Get-SkillTarget([string]$Name) {
    if ($Scope -eq "user") {
        switch ($Name) {
            { $_ -in @("codex", "copilot", "gemini") } {
                return Join-Path $Base ".agents/skills/resume-builder-cn"
            }
            "claude" { return Join-Path $Base ".claude/skills/resume-builder-cn" }
            "cursor" { return Join-Path $Base ".cursor/skills/resume-builder-cn" }
            "opencode" { return Join-Path $Base ".config/opencode/skills/resume-builder-cn" }
        }
    }
    switch ($Name) {
        { $_ -in @("codex", "copilot", "gemini") } {
            return Join-Path $Base ".agents/skills/resume-builder-cn"
        }
        "claude" { return Join-Path $Base ".claude/skills/resume-builder-cn" }
        "cursor" { return Join-Path $Base ".cursor/skills/resume-builder-cn" }
        "opencode" { return Join-Path $Base ".opencode/skills/resume-builder-cn" }
    }
}

function Test-SkillTarget([string]$Path) {
    $Required = @(
        "SKILL.md",
        "references/candidate_classification.md",
        "assets/templates/resume_ats_clean.html",
        "examples/quick_diagnosis_student_resume.md",
        "scripts/check_resume.py"
    )
    foreach ($Item in $Required) {
        if (-not (Test-Path (Join-Path $Path $Item) -PathType Leaf)) {
            throw "VERIFY FAIL: $(Join-Path $Path $Item)"
        }
    }
    Write-Host "VERIFY PASS: $Path"
}

$Targets = [ordered]@{}
foreach ($Name in $Platforms) {
    $Destination = Get-SkillTarget $Name
    if ($Name -in @("cursor", "opencode")) {
        Write-Warning "$Name is experimental and requires version-specific runtime verification."
    }
    Write-Host "PLAN: $Name | $Mode | $Source -> $Destination"
    $Targets[$Destination] = $true
}

if ($Verify) {
    foreach ($Destination in $Targets.Keys) {
        Test-SkillTarget $Destination
    }
    exit 0
}
if ($DryRun) {
    Write-Host "DRY RUN: no filesystem changes were made."
    exit 0
}

foreach ($Destination in $Targets.Keys) {
    if ($Destination -eq $Source) {
        Write-Host "SKIP: source already equals target: $Destination"
        Test-SkillTarget $Destination
        continue
    }
    if (Test-Path $Destination) {
        if (-not $Force) {
            throw "Refusing to overwrite existing target: $Destination"
        }
        $Timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
        $Backup = "$Destination.backup-$Timestamp"
        if ($PSCmdlet.ShouldProcess($Destination, "Move existing target to $Backup")) {
            Move-Item -LiteralPath $Destination -Destination $Backup
        }
    }
    $Parent = Split-Path -Parent $Destination
    New-Item -ItemType Directory -Path $Parent -Force | Out-Null

    if ($PSCmdlet.ShouldProcess($Destination, "Install resume-builder-cn using $Mode")) {
        switch ($Mode) {
            "symlink" {
                New-Item -ItemType SymbolicLink -Path $Destination -Target $Source | Out-Null
            }
            "junction" {
                New-Item -ItemType Junction -Path $Destination -Target $Source | Out-Null
            }
            "copy" {
                Copy-Item -Path $Source -Destination $Destination -Recurse
            }
        }
        Test-SkillTarget $Destination
    }
}

