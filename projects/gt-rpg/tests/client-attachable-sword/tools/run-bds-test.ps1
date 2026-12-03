[CmdletBinding()]
param(
    [string]$ServerRoot = 'D:\BedrockDevTools\blockbench-ai-verification-2026-12-03\bds-test-server-1.26.66.1',
    [string]$OutputDirectory = 'D:\BedrockDevTools\gt-rpg-sword-client-test-2026-12-03'
)

$ErrorActionPreference = 'Stop'
$testRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$serverFull = (Resolve-Path $ServerRoot).Path
$outputFull = [System.IO.Path]::GetFullPath($OutputDirectory)
if (-not $serverFull.StartsWith('D:\', [System.StringComparison]::OrdinalIgnoreCase) -or -not $outputFull.StartsWith('D:\', [System.StringComparison]::OrdinalIgnoreCase)) {
    throw 'BDS server and test outputs must remain on D:.'
}
$serverExe = Join-Path $serverFull 'bedrock_server.exe'
$propertiesPath = Join-Path $serverFull 'server.properties'
if (-not (Test-Path -LiteralPath $serverExe -PathType Leaf) -or -not (Test-Path -LiteralPath $propertiesPath -PathType Leaf)) {
    throw "BDS server executable or properties file is missing under $serverFull"
}

$bpSource = Join-Path $testRoot 'behavior_packs\gt_rpg_visual_test'
$rpSource = Join-Path $testRoot 'resource_packs\gt_rpg_visual_test'
$bpManifest = Get-Content -LiteralPath (Join-Path $bpSource 'manifest.json') -Raw | ConvertFrom-Json
$rpManifest = Get-Content -LiteralPath (Join-Path $rpSource 'manifest.json') -Raw | ConvertFrom-Json
$bpId = $bpManifest.header.uuid
$rpId = $rpManifest.header.uuid
$packVersion = @($bpManifest.header.version)
$worldName = 'ai-tool-qa-10_gt-rpg-sword-client'
$worldRoot = Join-Path $serverFull (Join-Path 'worlds' $worldName)
$baselineWorld = Join-Path $serverFull 'worlds\ai-tool-qa-00_baseline'
$bpInstall = Join-Path $serverFull 'behavior_packs\gt_rpg_visual_test_sword_test'
$rpInstall = Join-Path $serverFull 'resource_packs\gt_rpg_visual_test_sword_test'

New-Item -ItemType Directory -Force -Path $outputFull | Out-Null
$runId = '{0}-{1}' -f (Get-Date -Format 'yyyyMMdd-HHmmss'), ([guid]::NewGuid().ToString('N').Substring(0, 8))
$runRoot = Join-Path $outputFull (Join-Path 'bds-runs' $runId)
$appData = Join-Path $runRoot 'AppData'
$localAppData = Join-Path $runRoot 'LocalAppData'
$tempPath = Join-Path $runRoot 'Temp'
New-Item -ItemType Directory -Force -Path $runRoot, $appData, $localAppData, $tempPath | Out-Null
$markerPath = Join-Path $outputFull 'bds-sword-world-marker.json'

function Copy-Files([string]$Source, [string]$Destination) {
    if (-not (Test-Path -LiteralPath $Destination)) { New-Item -ItemType Directory -Path $Destination | Out-Null }
    Get-ChildItem -LiteralPath $Source -File -Recurse -Force | ForEach-Object {
        $relative = $_.FullName.Substring($Source.Length).TrimStart([char[]]@('\', '/'))
        $target = Join-Path $Destination $relative
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $target) | Out-Null
        Copy-Item -LiteralPath $_.FullName -Destination $target
        [System.IO.File]::SetLastWriteTimeUtc($target, $_.LastWriteTimeUtc)
    }
}

function Assert-PackCopy([string]$Source, [string]$Destination, [string]$ExpectedUuid) {
    if (-not (Test-Path -LiteralPath $Destination)) {
        Copy-Files $Source $Destination
        return
    }
    $installedManifestPath = Join-Path $Destination 'manifest.json'
    if (-not (Test-Path -LiteralPath $installedManifestPath -PathType Leaf)) { throw "Existing BDS pack folder is not ours; preserved: $Destination" }
    $installedManifest = Get-Content -LiteralPath $installedManifestPath -Raw | ConvertFrom-Json
    if ($installedManifest.header.uuid -ne $ExpectedUuid) { throw "Existing BDS pack UUID differs; preserved: $Destination" }
    $sourceFiles = @(Get-ChildItem -LiteralPath $Source -File -Recurse -Force)
    $installedFiles = @(Get-ChildItem -LiteralPath $Destination -File -Recurse -Force)
    if ($sourceFiles.Count -ne $installedFiles.Count) { throw "Existing BDS pack copy has changed; preserved: $Destination" }
    foreach ($file in $sourceFiles) {
        $relative = $file.FullName.Substring($Source.Length).TrimStart([char[]]@('\', '/'))
        $installedFile = Join-Path $Destination $relative
        if (-not (Test-Path -LiteralPath $installedFile) -or (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash -ne (Get-FileHash -LiteralPath $installedFile -Algorithm SHA256).Hash) {
            throw "Existing BDS pack file differs; preserved: $installedFile"
        }
    }
}

function Get-PropertyMap([string]$Text) {
    $map = @{}
    foreach ($line in ($Text -split "`r?`n")) {
        if ($line -match '^\s*([^#=]+?)\s*=\s*(.*?)\s*$') { $map[$matches[1]] = $matches[2] }
    }
    return $map
}

function Set-Property([string]$Text, [string]$Key, [string]$Value) {
    $pattern = '(?m)^' + [regex]::Escape($Key) + '=.*$'
    if ([regex]::Matches($Text, $pattern).Count -ne 1) { throw "server.properties must contain exactly one $Key=value line" }
    return [regex]::Replace($Text, $pattern, "$Key=$Value")
}

function Write-Utf8NoBom([string]$Path, [string]$Text) {
    [System.IO.File]::WriteAllText($Path, $Text, [System.Text.UTF8Encoding]::new($false))
}

$originalProperties = [System.IO.File]::ReadAllBytes($propertiesPath)
$originalPropertiesText = [System.Text.Encoding]::UTF8.GetString($originalProperties)
$propertyMap = Get-PropertyMap $originalPropertiesText
if ($propertyMap['server-ip'] -ne '127.0.0.1' -or $propertyMap['transport'] -ne 'nethernet' -or $propertyMap['enable-lan-visibility'] -ne 'false' -or $propertyMap['allow-list'] -ne 'true') {
    throw 'Refusing to start BDS without the verified loopback, Nethernet, LAN-disabled and allow-list settings.'
}
if ($propertyMap['content-log-file-enabled'] -ne 'true') { throw 'Content Log file collection is not enabled in the existing BDS configuration.' }
if (-not (Test-Path -LiteralPath $baselineWorld -PathType Container)) { throw "Isolated baseline world not found: $baselineWorld" }

$marker = $null
if (Test-Path -LiteralPath $markerPath -PathType Leaf) { $marker = Get-Content -LiteralPath $markerPath -Raw | ConvertFrom-Json }
if (Test-Path -LiteralPath $worldRoot -PathType Container) {
    if ($null -eq $marker -or $marker.worldName -ne $worldName -or $marker.behaviorPackUuid -ne $bpId -or $marker.resourcePackUuid -ne $rpId) {
        throw "Test world path already exists without this script's matching D: marker; preserved: $worldRoot"
    }
}
else {
    if ($null -ne $marker) { throw 'The marker exists but the isolated test world is missing; refusing ambiguous recovery.' }
    Copy-Files $baselineWorld $worldRoot
    Write-Utf8NoBom (Join-Path $worldRoot 'levelname.txt') 'GT RPG Sword Client Test 0.1.0'
}

Assert-PackCopy $bpSource $bpInstall $bpId
Assert-PackCopy $rpSource $rpInstall $rpId

$bpRef = [pscustomobject]@{ pack_id = $bpId; version = $packVersion }
$rpRef = [pscustomobject]@{ pack_id = $rpId; version = @($rpManifest.header.version) }
Write-Utf8NoBom (Join-Path $worldRoot 'world_behavior_packs.json') (ConvertTo-Json -InputObject $bpRef -AsArray -Depth 8)
Write-Utf8NoBom (Join-Path $worldRoot 'world_resource_packs.json') (ConvertTo-Json -InputObject $rpRef -AsArray -Depth 8)
$writtenBpRefs = Get-Content -LiteralPath (Join-Path $worldRoot 'world_behavior_packs.json') -Raw | ConvertFrom-Json
$writtenRpRefs = Get-Content -LiteralPath (Join-Path $worldRoot 'world_resource_packs.json') -Raw | ConvertFrom-Json
if (@($writtenBpRefs).Count -ne 1 -or $writtenBpRefs[0].pack_id -ne $bpId -or @($writtenRpRefs).Count -ne 1 -or $writtenRpRefs[0].pack_id -ne $rpId) {
    throw 'World pack reference files are not one-entry JSON arrays for the test BP/RP.'
}
$marker = [ordered]@{ worldName = $worldName; sourceWorld = 'ai-tool-qa-00_baseline'; behaviorPackUuid = $bpId; resourcePackUuid = $rpId }
$marker | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $markerPath -Encoding utf8

$versionInfo = (Get-Item -LiteralPath $serverExe).VersionInfo
$propsBackupPath = Join-Path $runRoot 'server.properties.original.bin'
[System.IO.File]::WriteAllBytes($propsBackupPath, $originalProperties)
$launchTime = [DateTime]::UtcNow
$process = $null
$stdoutTask = $null
$stderrTask = $null
$stdoutText = ''
$stderrText = ''
$normalStop = $false
$temporaryPropertiesWritten = $false
$failure = $null
$serverExitCode = $null

try {
    $temporaryProperties = $originalPropertiesText
    $temporaryProperties = Set-Property $temporaryProperties 'level-name' $worldName
    $temporaryProperties = Set-Property $temporaryProperties 'gamemode' 'creative'
    $temporaryProperties = Set-Property $temporaryProperties 'force-gamemode' 'true'
    $temporaryProperties = Set-Property $temporaryProperties 'allow-cheats' 'true'
    Write-Utf8NoBom $propertiesPath $temporaryProperties
    $temporaryPropertiesWritten = $true

    $startInfo = [System.Diagnostics.ProcessStartInfo]::new()
    $startInfo.FileName = $serverExe
    $startInfo.WorkingDirectory = $serverFull
    $startInfo.UseShellExecute = $false
    $startInfo.CreateNoWindow = $true
    $startInfo.RedirectStandardInput = $true
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true
    $startInfo.EnvironmentVariables['APPDATA'] = $appData
    $startInfo.EnvironmentVariables['LOCALAPPDATA'] = $localAppData
    $startInfo.EnvironmentVariables['TEMP'] = $tempPath
    $startInfo.EnvironmentVariables['TMP'] = $tempPath
    $process = [System.Diagnostics.Process]::new()
    $process.StartInfo = $startInfo
    if (-not $process.Start()) { throw 'BDS process did not start' }
    $stdoutTask = $process.StandardOutput.ReadToEndAsync()
    $stderrTask = $process.StandardError.ReadToEndAsync()

    Start-Sleep -Seconds 20
    if ($process.HasExited) { throw "BDS exited before shutdown (exit $($process.ExitCode))" }
    $udpEndpoints = @(Get-NetUDPEndpoint -OwningProcess $process.Id -ErrorAction Stop | Select-Object LocalAddress, LocalPort, OwningProcess)
    $gamePorts = @([int]$propertyMap['server-port'], [int]$propertyMap['server-portv6'])
    $gameEndpoints = @($udpEndpoints | Where-Object { $_.LocalPort -in $gamePorts })
    if (@($gameEndpoints | Where-Object { $_.LocalAddress -notin @('127.0.0.1', '::1') }).Count -gt 0) {
        throw "BDS game port is not loopback-bound; refusing to continue: $($gameEndpoints | ConvertTo-Json -Compress)"
    }

    $process.StandardInput.WriteLine('stop')
    $process.StandardInput.Flush()
    if (-not $process.WaitForExit(60000)) { throw 'BDS did not respond to the normal stop command within 60 seconds' }
    $normalStop = $true
}
catch { $failure = $_ }
finally {
    if ($null -ne $process -and -not $process.HasExited) {
        try {
            $process.StandardInput.WriteLine('stop')
            $process.StandardInput.Flush()
            if (-not $process.WaitForExit(20000)) { $process.Kill($true); $process.WaitForExit() }
        }
        catch { try { $process.Kill($true); $process.WaitForExit() } catch {} }
    }
    if ($null -ne $process) {
        if ($process.HasExited) { $serverExitCode = $process.ExitCode }
        try { if ($null -ne $stdoutTask) { $stdoutText = $stdoutTask.GetAwaiter().GetResult() } } catch {}
        try { if ($null -ne $stderrTask) { $stderrText = $stderrTask.GetAwaiter().GetResult() } } catch {}
        Write-Utf8NoBom (Join-Path $runRoot 'bds.stdout.log') $stdoutText
        Write-Utf8NoBom (Join-Path $runRoot 'bds.stderr.log') $stderrText
        $process.Dispose()
    }
    if ($temporaryPropertiesWritten) { [System.IO.File]::WriteAllBytes($propertiesPath, $originalProperties) }
}

if ($null -ne $failure) { throw $failure }
if (-not $normalStop) { throw 'BDS did not complete a normal stop' }
if ($stdoutText -notmatch '(?i)server started') { throw "BDS startup marker not found in stdout: $(Join-Path $runRoot 'bds.stdout.log')" }
if ($stdoutText -notmatch [regex]::Escape($bpId) -and $stdoutText -notmatch 'GT RPG Sword Client Test') { throw 'BDS log did not show the test pack in the loaded pack stack' }
$listenPattern = '(?i)Accepting clients on 127\.0\.0\.1:' + [regex]::Escape($propertyMap['server-port'])
if ($stdoutText -notmatch $listenPattern) { throw 'BDS did not confirm the configured loopback game listener in stdout' }
if ($serverExitCode -ne 0) { throw "BDS normal stop returned exit code $serverExitCode" }

$contentLogPath = $null
$contentLogMatch = [regex]::Match($stdoutText, '(?im)Writing log to:\s*(?<path>[^\r\n]+)')
if ($contentLogMatch.Success) { $contentLogPath = $contentLogMatch.Groups['path'].Value.Trim().Trim('"') }
$contentLogs = @()
if ($contentLogPath -and (Test-Path -LiteralPath $contentLogPath -PathType Leaf)) {
    $copiedLog = Join-Path $runRoot (Split-Path -Leaf $contentLogPath)
    Copy-Item -LiteralPath $contentLogPath -Destination $copiedLog
    $contentLogs = @([pscustomobject]@{ FullName = $copiedLog; OriginalPath = $contentLogPath })
}
if ($contentLogs.Count -eq 0) { $contentLogs = @(Get-ChildItem -LiteralPath $runRoot -File -Recurse -Force | Where-Object { $_.Name -match 'ContentLog' -and $_.LastWriteTimeUtc -ge $launchTime }) }
$contentLogCollected = $contentLogs.Count -gt 0
$contentLogText = if ($contentLogCollected) { ($contentLogs | ForEach-Object { Get-Content -LiteralPath $_.FullName -Raw }) -join "`n" } else { '' }
if ($contentLogCollected) { Write-Utf8NoBom (Join-Path $runRoot 'content-log-collected.txt') $contentLogText }
else { Write-Utf8NoBom (Join-Path $runRoot 'content-log-missing.txt') "BDS enabled disk logging and reported path '$contentLogPath', but created no file during this run. Stdout and stderr remain preserved separately." }
$packErrors = @($contentLogText -split "`r?`n" | Where-Object { $_ -match '(?i)\[(item|texture|resource|error)\].*(error|failed)|\[error\]' -and $_ -match '(?i)gt_rpg_visual_test|prototype_sword|GT RPG Sword Client Test' })
if ($packErrors.Count -gt 0) { throw "BDS Content Log reports test-pack errors; see $(Join-Path $runRoot 'content-log-collected.txt')" }

$result = [ordered]@{
    status = if ($contentLogCollected) { 'ENGINE_PASS' } else { 'ENGINE_INCOMPLETE_CONTENTLOG_MISSING' }
    engineStartupStatus = 'ENGINE_PASS'
    serverVersion = $versionInfo.ProductVersion
    serverExecutable = $serverExe
    world = $worldName
    sourceWorldCopied = 'ai-tool-qa-00_baseline'
    behaviorPackUuid = $bpId
    resourcePackUuid = $rpId
    stdout = Join-Path $runRoot 'bds.stdout.log'
    stderr = Join-Path $runRoot 'bds.stderr.log'
    contentLogs = @($contentLogs | ForEach-Object FullName)
    contentLogCollected = $contentLogCollected
    contentLogOriginalPath = $contentLogPath
    auxiliaryUdpEndpoints = @($udpEndpoints | Where-Object { $_.LocalPort -notin $gamePorts })
    collectedContentLog = if ($contentLogCollected) { Join-Path $runRoot 'content-log-collected.txt' } else { $null }
    missingContentLogNote = if (-not $contentLogCollected) { Join-Path $runRoot 'content-log-missing.txt' } else { $null }
    packSpecificErrors = $packErrors.Count
    normalStop = $normalStop
    exitCode = $serverExitCode
    serverPropertiesRestoredByteForByte = [System.Collections.StructuralComparisons]::StructuralEqualityComparer.Equals([System.IO.File]::ReadAllBytes($propertiesPath), $originalProperties)
    runDirectory = $runRoot
}
if (-not $result.serverPropertiesRestoredByteForByte) { throw 'Original server.properties was not restored byte-for-byte' }
$resultPath = Join-Path $runRoot 'bds-result.json'
$result | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $resultPath -Encoding utf8
$result | ConvertTo-Json -Depth 8
if (-not $contentLogCollected) { throw "BDS Content Log file was not created or collected; see $runRoot" }
