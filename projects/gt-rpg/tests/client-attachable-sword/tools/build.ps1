[CmdletBinding()]
param(
    [string]$OutputDirectory = 'D:\BedrockDevTools\gt-rpg-sword-client-test-2026-12-03'
)

$ErrorActionPreference = 'Stop'
$testRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$outputFull = [System.IO.Path]::GetFullPath($OutputDirectory)
if (-not $outputFull.StartsWith('D:\', [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "Build outputs must remain on D:. Got: $outputFull"
}

$mctCli = Join-Path $env:LOCALAPPDATA 'BedrockDevTools\mct\0.21.0\node_modules\@minecraft\creator-tools\cli\index.mjs'
if (-not (Test-Path -LiteralPath $mctCli -PathType Leaf)) { throw "Pinned MCT 0.21.0 CLI not found: $mctCli" }
New-Item -ItemType Directory -Force -Path $outputFull | Out-Null
$runId = '{0}-{1}' -f (Get-Date -Format 'yyyyMMdd-HHmmss'), ([guid]::NewGuid().ToString('N').Substring(0, 8))
$runRoot = Join-Path $outputFull (Join-Path 'build-runs' $runId)
New-Item -ItemType Directory -Force -Path $runRoot, (Join-Path $runRoot 'tmp') | Out-Null
$oldTemp = $env:TEMP
$oldTmp = $env:TMP
$env:TEMP = Join-Path $runRoot 'tmp'
$env:TMP = $env:TEMP

function Copy-PackFiles([string]$Source, [string]$Destination) {
    if (-not (Test-Path -LiteralPath $Destination)) { New-Item -ItemType Directory -Path $Destination | Out-Null }
    Get-ChildItem -LiteralPath $Source -File -Recurse | ForEach-Object {
        $relative = $_.FullName.Substring($Source.Length).TrimStart([char[]]@('\', '/'))
        $target = Join-Path $Destination $relative
        $targetDirectory = Split-Path -Parent $target
        New-Item -ItemType Directory -Force -Path $targetDirectory | Out-Null
        Copy-Item -LiteralPath $_.FullName -Destination $target
        [System.IO.File]::SetLastWriteTimeUtc($target, $_.LastWriteTimeUtc)
    }
}

function Invoke-MctValidation([string]$Suite, [string]$Stage, [string]$Reports) {
    New-Item -ItemType Directory -Force -Path $Reports | Out-Null
    $stdoutPath = Join-Path $runRoot "mct-$Suite.stdout.json"
    $stderrPath = Join-Path $runRoot "mct-$Suite.stderr.log"
    Push-Location $runRoot
    try {
        & node $mctCli validate $Suite -i $Stage --single --json --isolated --offline --force -o $Reports 1> $stdoutPath 2> $stderrPath
        $exitCode = $LASTEXITCODE
    }
    finally { Pop-Location }
    if ($exitCode -ne 0) { throw "MCT $Suite validation exited $exitCode; see $stdoutPath and $stderrPath" }
    $report = Get-Content -LiteralPath $stdoutPath -Raw | ConvertFrom-Json
    if ($report.projects.Count -ne 1) { throw "MCT $Suite did not validate exactly one staged project" }
    $items = @($report.projects[0].items)
    $errors = @($items | Where-Object type -eq 'error')
    if ($report.errors -gt 0 -or $errors.Count -gt 0) {
        throw "MCT $Suite reported $($report.errors) errors; see $stdoutPath"
    }
    $warnings = @($items | Where-Object type -eq 'warning')
    $allowedWarning = 'JSON|Structure issue|/resource_packs/gt_rpg_visual_test/textures/item_texture.json'
    $unexpected = @($warnings | Where-Object { "$($_.generatorId)|$($_.message)|$($_.path)" -ne $allowedWarning })
    if ($unexpected.Count -gt 0) { throw "MCT $Suite produced an unclassified warning; see $stdoutPath" }
    return [pscustomobject]@{
        suite = $Suite
        status = if ($warnings.Count -eq 0) { 'PASS' } else { 'PASS_WITH_KNOWN_WARNING' }
        errors = $errors.Count
        warnings = @($warnings | Select-Object generatorId, message, path)
        recommendations = @($items | Where-Object type -eq 'recommendation' | Select-Object generatorId, message, path)
        stdout = $stdoutPath
        stderr = $stderrPath
    }
}

function Invoke-MctExport([string]$Stage, [string]$Tag) {
    $folder = Join-Path $runRoot $Tag
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
    $zipPath = Join-Path $folder 'GT-RPG-Sword-Client-Test-0.1.0.mcaddon'
    $stdoutPath = Join-Path $folder 'export.stdout.json'
    $stderrPath = Join-Path $folder 'export.stderr.log'
    Push-Location $runRoot
    try {
        & node $mctCli export addon -i $Stage -o $folder --of $zipPath --format mcaddon --single --isolated --offline --json 1> $stdoutPath 2> $stderrPath
        $exitCode = $LASTEXITCODE
    }
    finally { Pop-Location }
    if ($exitCode -ne 0) { throw "MCT export $Tag exited $exitCode; see $stdoutPath and $stderrPath" }
    $result = Get-Content -LiteralPath $stdoutPath -Raw | ConvertFrom-Json
    if (-not $result.success -or $result.format -ne 'mcaddon' -or -not (Test-Path -LiteralPath $zipPath -PathType Leaf)) {
        throw "MCT export $Tag did not produce a successful .mcaddon"
    }
    return [pscustomobject]@{ path = $zipPath; sha256 = (Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash; bytes = (Get-Item -LiteralPath $zipPath).Length }
}

try {
    $nodeVersion = (& node --version 2>&1 | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { throw 'Node.js is not available' }
    $mctVersion = (& node $mctCli --version 2>&1 | Out-String).Trim()
    if ($mctVersion -notmatch '0\.21\.0') { throw "Unexpected MCT CLI version: $mctVersion" }

    & node (Join-Path $PSScriptRoot 'make-icon.mjs') 1> (Join-Path $runRoot 'make-icon.stdout.json') 2> (Join-Path $runRoot 'make-icon.stderr.log')
    if ($LASTEXITCODE -ne 0) { throw 'make-icon failed' }
    & node (Join-Path $PSScriptRoot 'normalize-exports.mjs') 1> (Join-Path $runRoot 'normalize.stdout.json') 2> (Join-Path $runRoot 'normalize.stderr.log')
    if ($LASTEXITCODE -ne 0) { throw 'Blockbench export normalization failed' }
    & node (Join-Path $PSScriptRoot 'validate.mjs') 1> (Join-Path $runRoot 'static-validation.json') 2> (Join-Path $runRoot 'static-validation.stderr.log')
    if ($LASTEXITCODE -ne 0) { throw 'Static validation process failed' }
    $static = Get-Content -LiteralPath (Join-Path $runRoot 'static-validation.json') -Raw | ConvertFrom-Json
    if ($static.status -ne 'STATIC_PASS' -or $static.errors.Count -gt 0) { throw 'Static validation did not pass' }

    $stage = Join-Path $runRoot 'stage'
    New-Item -ItemType Directory -Path $stage | Out-Null
    foreach ($pack in @('behavior_packs', 'resource_packs')) {
        Copy-PackFiles (Join-Path $testRoot $pack) (Join-Path $stage $pack)
    }

    $mctMain = Invoke-MctValidation 'main' $stage (Join-Path $runRoot 'mct-reports-main')
    $mctAddon = Invoke-MctValidation 'addon' $stage (Join-Path $runRoot 'mct-reports-addon')
    $exportA = Invoke-MctExport $stage 'export-a'
    $exportB = Invoke-MctExport $stage 'export-b'
    if ($exportA.sha256 -ne $exportB.sha256) { throw "MCT export is not reproducible: $($exportA.sha256) != $($exportB.sha256)" }

    $finalAddon = Join-Path $outputFull 'GT-RPG-Sword-Client-Test-0.1.0.mcaddon'
    if (Test-Path -LiteralPath $finalAddon -PathType Leaf) {
        $existingHash = (Get-FileHash -LiteralPath $finalAddon -Algorithm SHA256).Hash
        if ($existingHash -ne $exportA.sha256) { throw "Existing output differs; preserved without overwrite: $finalAddon" }
    }
    else { Copy-Item -LiteralPath $exportA.path -Destination $finalAddon }

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $archive = [System.IO.Compression.ZipFile]::OpenRead($finalAddon)
    try {
        $entryNames = @($archive.Entries | ForEach-Object FullName)
        $requiredEntries = @(
            'gt_rpg_visual_test_bp/manifest.json',
            'gt_rpg_visual_test_bp/items/prototype_sword.json',
            'gt_rpg_visual_test_rp/manifest.json',
            'gt_rpg_visual_test_rp/attachables/prototype_sword.json',
            'gt_rpg_visual_test_rp/models/entity/prototype_sword.geo.json',
            'gt_rpg_visual_test_rp/animations/prototype_sword.animation.json',
            'gt_rpg_visual_test_rp/textures/item_texture.json',
            'gt_rpg_visual_test_rp/textures/gt_rpg/visual_test/prototype_sword_icon.png',
            'gt_rpg_visual_test_rp/textures/gt_rpg/visual_test/prototype_sword.png'
        )
        foreach ($required in $requiredEntries) { if ($entryNames -notcontains $required) { throw "Package is missing $required" } }
        if (@($entryNames | Where-Object { $_ -match 'manifest\.json$' }).Count -ne 2) { throw 'Package must contain exactly one BP and one RP manifest' }
    }
    finally { $archive.Dispose() }

    $result = [ordered]@{
        status = 'PACKAGE_PASS'
        node = $nodeVersion
        mct = $mctVersion
        static = $static
        mctMain = $mctMain
        mctAddon = $mctAddon
        exports = @($exportA, $exportB)
        reproducibleSha256 = $exportA.sha256
        finalAddon = $finalAddon
        finalAddonSha256 = (Get-FileHash -LiteralPath $finalAddon -Algorithm SHA256).Hash
        archiveEntries = $entryNames
        runDirectory = $runRoot
    }
    $resultPath = Join-Path $outputFull 'build-result.json'
    $result | ConvertTo-Json -Depth 15 | Set-Content -LiteralPath $resultPath -Encoding utf8
    $result | ConvertTo-Json -Depth 15
}
finally {
    $env:TEMP = $oldTemp
    $env:TMP = $oldTmp
}
