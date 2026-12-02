$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$installedRoot = 'C:/Users/una/.codex/skills/zoomcharts-powerbi'
$before = Get-Content -LiteralPath 'C:/Users/una/.codex/visualizations/2026/12/01/01a2310e-596f-7ae0-8812-ae652c1be672/additional-before-hashes.json' -Raw | ConvertFrom-Json
$files = @((Get-Item (Join-Path $repoRoot 'SKILL.md')))
foreach ($folder in @('agents','assets','references','scripts')) {
    $files += Get-ChildItem (Join-Path $repoRoot $folder) -File -Recurse | Where-Object { $_.FullName -notmatch '[\\/]__pycache__[\\/]|\.pyc$' }
}
$changed = @()
# Check all predecessor hashes before writing anything, preserving concurrent installed edits.
foreach ($file in $files) {
    $relative = $file.FullName.Substring($repoRoot.Length+1)
    $dest = Join-Path $installedRoot $relative
    $old = $before.PSObject.Properties[$relative]
    if ($old) {
        if (-not (Test-Path -LiteralPath $dest) -or (Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash -ne $old.Value) { throw "Installed predecessor changed: $relative" }
    } elseif (Test-Path -LiteralPath $dest) { throw "Unexpected installed new file: $relative" }
    if (-not $old -or (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash -ne $old.Value) { $changed += $file }
}
foreach ($file in $changed) {
    $relative = $file.FullName.Substring($repoRoot.Length+1)
    $dest = Join-Path $installedRoot $relative
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dest) | Out-Null
    Copy-Item -LiteralPath $file.FullName -Destination $dest
}
foreach ($file in $files) {
    $relative = $file.FullName.Substring($repoRoot.Length+1)
    if ((Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash -ne (Get-FileHash -LiteralPath (Join-Path $installedRoot $relative) -Algorithm SHA256).Hash) { throw "Sync mismatch: $relative" }
}
[pscustomobject]@{Copied=$changed.Count; Matched=$files.Count; Changed=@($changed | ForEach-Object {$_.FullName.Substring($repoRoot.Length+1)})} | ConvertTo-Json
