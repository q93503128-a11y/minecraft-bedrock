[CmdletBinding()]
param(
    [string]$OutputDirectory = 'D:\BedrockDevTools\gt-rpg-sword-display-sensei-2026-12-04\reproducible-build'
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
$oldPath = $env:PATH
$oldRenderHome = $env:BB_RENDER_HOME
$env:TEMP = Join-Path $runRoot 'tmp'
$env:TMP = $env:TEMP
$headlessRoot = 'D:\BedrockDevTools\blockbench-ai-verification-2026-12-03\blockbench-headless-97a8a80d-installed'
$headlessBin = Join-Path $headlessRoot 'node_modules\.bin'
$headlessCall = Join-Path $headlessRoot 'headless\call.ts'
$bun = Join-Path $headlessBin 'bun.exe'
if (-not (Test-Path -LiteralPath $headlessCall -PathType Leaf) -or -not (Test-Path -LiteralPath $bun -PathType Leaf)) { throw 'Pinned Blockbench Headless MCP CLI files are missing' }
$headlessCommit = (& git -C $headlessRoot rev-parse HEAD 2>&1 | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $headlessCommit -ne '97a8a80d3a37bf95c5e136d93d2c7da399fff753') { throw "Unexpected Blockbench Headless MCP checkout: $headlessCommit" }
$env:PATH = "$headlessBin;$env:PATH"
$env:BB_RENDER_HOME = Join-Path $outputFull 'render-home'

function Invoke-Headless([string]$Tool, [hashtable]$Arguments, [string]$Tag) {
    $stdoutPath = Join-Path $runRoot "headless-$Tag.stdout.json"
    $stderrPath = Join-Path $runRoot "headless-$Tag.stderr.log"
    $json = $Arguments | ConvertTo-Json -Compress -Depth 15
    & $bun $headlessCall --root $testRoot $Tool $json 1> $stdoutPath 2> $stderrPath
    $exitCode = $LASTEXITCODE
    if ($exitCode -ne 0) { throw "Blockbench Headless $Tool exited $exitCode; see $stdoutPath and $stderrPath" }
    return Get-Content -LiteralPath $stdoutPath -Raw
}

function Copy-PackFiles([string]$Source, [string]$Destination) {
    $stableZipTime = [DateTime]::new(2000, 1, 1, 0, 0, 0, [DateTimeKind]::Utc)
    if (-not (Test-Path -LiteralPath $Destination)) { New-Item -ItemType Directory -Path $Destination | Out-Null }
    Get-ChildItem -LiteralPath $Source -File -Recurse | ForEach-Object {
        $relative = $_.FullName.Substring($Source.Length).TrimStart([char[]]@('\', '/'))
        $target = Join-Path $Destination $relative
        $targetDirectory = Split-Path -Parent $target
        New-Item -ItemType Directory -Force -Path $targetDirectory | Out-Null
        Copy-Item -LiteralPath $_.FullName -Destination $target
        [System.IO.File]::SetLastWriteTimeUtc($target, $stableZipTime)
    }
    Get-ChildItem -LiteralPath $Destination -Directory -Recurse | ForEach-Object { [System.IO.Directory]::SetLastWriteTimeUtc($_.FullName, $stableZipTime) }
    [System.IO.Directory]::SetLastWriteTimeUtc($Destination, $stableZipTime)
}

function Normalize-StagedTextAssets([string]$Root) {
    $utf8NoBom = [System.Text.UTF8Encoding]::new($false)
    $stableZipTime = [DateTime]::new(2000, 1, 1, 0, 0, 0, [DateTimeKind]::Utc)
    $files = @(Get-ChildItem -LiteralPath $Root -File -Recurse | Where-Object { $_.Extension -in @('.json', '.lang') })
    foreach ($file in $files) {
        $text = [System.IO.File]::ReadAllText($file.FullName, [System.Text.Encoding]::UTF8)
        $text = [regex]::Replace($text, "`r`n?", "`n")
        [System.IO.File]::WriteAllText($file.FullName, $text, $utf8NoBom)
        [System.IO.File]::SetLastWriteTimeUtc($file.FullName, $stableZipTime)
        $bytes = [System.IO.File]::ReadAllBytes($file.FullName)
        if ($bytes -contains [byte]0x0D) { throw "Staged text file is not LF-normalized: $($file.FullName)" }
        if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) {
            throw "Staged text file has a UTF-8 BOM: $($file.FullName)"
        }
    }
    return [pscustomobject]@{ files = $files.Count; encoding = 'UTF-8 without BOM'; lineEnding = 'LF' }
}

function Normalize-McaddonTimestamps([string]$ArchivePath) {
    Add-Type -AssemblyName System.IO.Compression
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $temporaryArchive = "$ArchivePath.normalized"
    $stableZipTime = [DateTimeOffset]::new([DateTime]::SpecifyKind([DateTime]::new(2000, 1, 1, 0, 0, 0), [DateTimeKind]::Utc))
    $sourceArchive = [System.IO.Compression.ZipFile]::OpenRead($ArchivePath)
    $targetStream = [System.IO.File]::Open($temporaryArchive, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
    $targetArchive = [System.IO.Compression.ZipArchive]::new($targetStream, [System.IO.Compression.ZipArchiveMode]::Create, $false)
    try {
        foreach ($sourceEntry in $sourceArchive.Entries) {
            $targetEntry = $targetArchive.CreateEntry($sourceEntry.FullName, [System.IO.Compression.CompressionLevel]::Optimal)
            $targetEntry.LastWriteTime = $stableZipTime
            $sourceStream = $sourceEntry.Open()
            $targetEntryStream = $targetEntry.Open()
            try { $sourceStream.CopyTo($targetEntryStream) }
            finally { $targetEntryStream.Dispose(); $sourceStream.Dispose() }
        }
    }
    finally {
        $targetArchive.Dispose()
        $targetStream.Dispose()
        $sourceArchive.Dispose()
    }
    Move-Item -LiteralPath $temporaryArchive -Destination $ArchivePath -Force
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
    $zipPath = Join-Path $folder 'GT-RPG-Sword-Client-Test-0.1.1.mcaddon'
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
    Normalize-McaddonTimestamps $zipPath
    return [pscustomobject]@{ path = $zipPath; sha256 = (Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash; bytes = (Get-Item -LiteralPath $zipPath).Length }
}

try {
    $nodeVersion = (& node --version 2>&1 | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { throw 'Node.js is not available' }
    $mctVersion = (& node $mctCli --version 2>&1 | Out-String).Trim()
    if ($mctVersion -notmatch '0\.21\.0') { throw "Unexpected MCT CLI version: $mctVersion" }

    & node (Join-Path $PSScriptRoot 'make-icon.mjs') 1> (Join-Path $runRoot 'make-icon.stdout.json') 2> (Join-Path $runRoot 'make-icon.stderr.log')
    if ($LASTEXITCODE -ne 0) { throw 'make-icon failed' }
    & node (Join-Path $PSScriptRoot 'ensure-display-sensei-binding.mjs') 1> (Join-Path $runRoot 'binding.stdout.json') 2> (Join-Path $runRoot 'binding.stderr.log')
    if ($LASTEXITCODE -ne 0) { throw 'Display Sensei root binding preparation failed' }

    $modelFile = 'assets/prototype_sword_display_sensei.bbmodel'
    $headlessInfo = (Invoke-Headless 'bbmodel_info' @{ file = $modelFile } 'info') | ConvertFrom-Json
    if ($headlessInfo.format -ne 'bedrock' -or $headlessInfo.counts.groups -ne 1 -or $headlessInfo.counts.cubes -ne 8) {
        throw 'Headless MCP model identity or structure changed unexpectedly'
    }
    $headlessGeometry = (Invoke-Headless 'bbmodel_validate' @{ file = $modelFile; block_limits = 'none' } 'geometry-validation') | ConvertFrom-Json
    if ($headlessGeometry.summary.errors -ne 0 -or $headlessGeometry.summary.warnings -ne 0) {
        throw 'Blockbench geometry validation reported errors or warnings'
    }
    $headlessAnimations = (Invoke-Headless 'bbmodel_validate_animations' @{ file = $modelFile; sample_rate = 20 } 'animation-validation') | ConvertFrom-Json
    if ($headlessAnimations.summary.errors -ne 0 -or $headlessAnimations.summary.warnings -ne 0) {
        throw 'Blockbench animation validation reported errors or warnings'
    }
    [void](Invoke-Headless 'bbmodel_export_bedrock_geometry' @{
        file = $modelFile
        output = 'resource_packs/gt_rpg_visual_test/models/entity/prototype_sword.geo.json'
        identifier = 'geometry.gt_rpg_visual_test.prototype_sword'
        overwrite = $true
    } 'geometry-export')
    [void](Invoke-Headless 'bbmodel_export_bedrock_animation' @{
        file = $modelFile
        output = 'resource_packs/gt_rpg_visual_test/animations/prototype_sword.animation.json'
        overwrite = $true
    } 'animation-export')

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
    $textNormalization = Normalize-StagedTextAssets $stage

    $mctMain = Invoke-MctValidation 'main' $stage (Join-Path $runRoot 'mct-reports-main')
    $mctAddon = Invoke-MctValidation 'addon' $stage (Join-Path $runRoot 'mct-reports-addon')
    $exportA = Invoke-MctExport $stage 'export-a'
    $exportB = Invoke-MctExport $stage 'export-b'
    if ($exportA.sha256 -ne $exportB.sha256) { throw "MCT export is not reproducible: $($exportA.sha256) != $($exportB.sha256)" }

    $finalAddon = Join-Path $outputFull 'GT-RPG-Sword-Client-Test-0.1.1.mcaddon'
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
        headless = [ordered]@{
            version = '1.10.1'
            commit = $headlessCommit
            geometry = $headlessGeometry.summary
            animations = $headlessAnimations.summary
            model = $headlessInfo
        }
        static = $static
        stagedTextNormalization = $textNormalization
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
    $env:PATH = $oldPath
    $env:BB_RENDER_HOME = $oldRenderHome
}
