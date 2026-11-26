[CmdletBinding()]
param(
    [string]$PythonExecutable = 'python',
    [string]$ValidationDependencies,
    [string[]]$SkillPath
)

$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
if (-not $ValidationDependencies) {
    $ValidationDependencies = Join-Path (Split-Path -Parent $repositoryRoot) '.skill-validation-deps'
}
if (-not (Test-Path -LiteralPath (Join-Path $ValidationDependencies 'yaml/__init__.py') -PathType Leaf)) {
    throw "PyYAML validation dependencies not found at '$ValidationDependencies'. Supply -ValidationDependencies with the existing dependency folder."
}
$dependencyRoot = (Resolve-Path -LiteralPath $ValidationDependencies).Path
$validatorPath = Join-Path $env:USERPROFILE '.codex/skills/.system/skill-creator/scripts/quick_validate.py'
if (-not (Test-Path -LiteralPath $validatorPath -PathType Leaf)) {
    throw "Standard skill validator not found at '$validatorPath'."
}
if (-not $SkillPath) {
    $SkillPath = @($repositoryRoot, (Join-Path $env:USERPROFILE '.codex/skills/zoomcharts-powerbi'))
}
$resolvedSkills = @($SkillPath | ForEach-Object { (Resolve-Path -LiteralPath $_).Path })
$previousPythonPath = [Environment]::GetEnvironmentVariable('PYTHONPATH', 'Process')
try {
    $env:PYTHONPATH = $dependencyRoot
    if ($previousPythonPath) {
        $env:PYTHONPATH += [IO.Path]::PathSeparator + $previousPythonPath
    }
    & $PythonExecutable -B -X utf8 -c 'import sys,yaml; print("Python:",sys.executable); print("PyYAML:",yaml.__version__); print("Module:",yaml.__file__)'
    if ($LASTEXITCODE -ne 0) { throw 'Python could not load the validation dependencies.' }
    foreach ($targetSkill in $resolvedSkills) {
        Write-Host "Validating: $targetSkill"
        & $PythonExecutable -B -X utf8 $validatorPath $targetSkill
        if ($LASTEXITCODE -ne 0) { throw "Standard validation failed for '$targetSkill'." }
    }
}
finally {
    if ($null -eq $previousPythonPath) {
        Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
    }
    else {
        [Environment]::SetEnvironmentVariable('PYTHONPATH', $previousPythonPath, 'Process')
    }
}
