[CmdletBinding()]
param(
    [ValidateRange(1, 200)]
    [int]$DiscoverCount = 40,

    [ValidateRange(1, 3000)]
    [int]$DiscoveryScanLimit = 300,

    [ValidateRange(0, 500)]
    [int]$ExistingRefreshLimit = 40,

    [switch]$PreflightOnly
)

$ErrorActionPreference = 'Stop'
$backendDir = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$projectRoot = (Resolve-Path (Join-Path $backendDir '..')).Path
$pythonExe = Join-Path $backendDir '.venv\Scripts\python.exe'
$envFile = Join-Path $backendDir '.env'
$logDir = Join-Path $projectRoot 'tmp\species-enrichment\logs'
$timestamp = Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$script:logPath = Join-Path $logDir "enrich_windows_$timestamp.log"

New-Item -ItemType Directory -Path $logDir -Force | Out-Null

function Write-RunLog {
    param([string]$Message)
    $line = "$(Get-Date -Format 'yyyy-MM-ddTHH:mm:ssK') $Message"
    [Console]::Out.WriteLine($line)
    Add-Content -LiteralPath $script:logPath -Value $line -Encoding utf8
}

function Read-DotEnvValue {
    param([string]$Name)
    $line = Get-Content -LiteralPath $envFile -Encoding utf8 |
        Where-Object { $_ -match "^\s*$([regex]::Escape($Name))\s*=" } |
        Select-Object -Last 1
    if (-not $line) { return $null }
    $value = ($line -replace "^\s*$([regex]::Escape($Name))\s*=\s*", '').Trim()
    return $value.Trim('"').Trim("'")
}

function Get-DatabaseHost {
    param([string]$DatabaseUrl)
    if ($DatabaseUrl -match '@(?<host>\[[^\]]+\]|[^:/?#]+)') {
        return $Matches.host.Trim('[', ']').ToLowerInvariant()
    }
    return $null
}

function Invoke-LoggedPython {
    param(
        [Parameter(Mandatory = $true)]
        [string[]]$Arguments,
        [Parameter(Mandatory = $true)]
        [string]$Label
    )
    Write-RunLog "command_start label=$Label"
    $previousErrorAction = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $output = @(& $pythonExe @Arguments 2>&1)
        $exitCode = $LASTEXITCODE
    }
    finally {
        $ErrorActionPreference = $previousErrorAction
    }
    $textLines = @($output | ForEach-Object { $_.ToString() })
    foreach ($textLine in $textLines) {
        [Console]::Out.WriteLine($textLine)
        Add-Content -LiteralPath $script:logPath -Value $textLine -Encoding utf8
    }
    Write-RunLog "command_end label=$Label exit_code=$exitCode"
    return [PSCustomObject]@{
        ExitCode = $exitCode
        Lines = $textLines
    }
}

function Get-SummaryCounter {
    param(
        [string[]]$Lines,
        [string]$Name
    )
    $summary = $Lines | Where-Object { $_ -match '^summary\s' } | Select-Object -Last 1
    if ($summary -and $summary -match "(?:^|\s)$([regex]::Escape($Name))=(?<value>\d+)(?:\s|$)") {
        return [int]$Matches.value
    }
    return 0
}

function Invoke-SpeciesStats {
    return Invoke-LoggedPython -Arguments @(
        '-m', 'scripts.species_enrichment_stats'
    ) -Label 'species_stats'
}

try {
    Write-RunLog "run_start log=$script:logPath"
    if (-not (Test-Path -LiteralPath $pythonExe -PathType Leaf)) {
        throw 'Required backend virtualenv Python is missing'
    }
    if (-not (Test-Path -LiteralPath $envFile -PathType Leaf)) {
        throw 'backend/.env is missing'
    }

    $databaseUrl = Read-DotEnvValue -Name 'DATABASE_URL'
    $remoteDatabaseUrl = Read-DotEnvValue -Name 'REMOTE_DATABASE_URL'
    $localHost = Get-DatabaseHost -DatabaseUrl $databaseUrl
    $remoteHost = Get-DatabaseHost -DatabaseUrl $remoteDatabaseUrl
    $localNames = @('localhost', '127.0.0.1', '::1')
    if (-not $databaseUrl -or $localHost -notin $localNames) {
        throw 'DATABASE_URL must point to localhost'
    }
    if (-not $remoteDatabaseUrl -or -not $remoteHost -or $remoteHost -in $localNames) {
        throw 'REMOTE_DATABASE_URL must be configured and non-local'
    }
    Write-RunLog 'configuration_check=OK database=local remote=nonlocal secrets=redacted'

    Push-Location $backendDir
    try {
        $beforeStats = Invoke-SpeciesStats
        if ($beforeStats.ExitCode -ne 0) { throw 'Initial species statistics failed' }
        if ($PreflightOnly) {
            Write-RunLog 'preflight_only=OK'
            exit 0
        }

        $discovery = Invoke-LoggedPython -Arguments @(
            '-m', 'scripts.enrich_species_from_wikipedia',
            '--discover-new', [string]$DiscoverCount,
            '--discovery-scan-limit', [string]$DiscoveryScanLimit
        ) -Label 'discover_new_species'
        if ($discovery.ExitCode -ne 0) { throw 'New-species discovery failed' }

        $created = Get-SummaryCounter -Lines $discovery.Lines -Name 'created'
        $errors = Get-SummaryCounter -Lines $discovery.Lines -Name 'errors'
        if ($errors -ne 0) { throw "Discovery reported errors=$errors" }

        if ($ExistingRefreshLimit -gt 0) {
            $refresh = Invoke-LoggedPython -Arguments @(
                '-m', 'scripts.enrich_species_from_wikipedia',
                '--refresh', '--limit', [string]$ExistingRefreshLimit
            ) -Label 'refresh_existing_species'
            if ($refresh.ExitCode -ne 0) { throw 'Existing-species enrichment failed' }
        }

        $partials = Invoke-LoggedPython -Arguments @(
            '-m', 'scripts.enrich_species_from_wikipedia',
            '--import-staged-partials'
        ) -Label 'import_safe_partials'
        if ($partials.ExitCode -ne 0) { throw 'Safe partial import failed' }

        $ranges = Invoke-LoggedPython -Arguments @(
            '-m', 'scripts.enrich_species_from_wikipedia',
            '--backfill-staged-ranges'
        ) -Label 'backfill_ranges'
        if ($ranges.ExitCode -ne 0) { throw 'Range backfill failed' }

        $afterStats = Invoke-SpeciesStats
        if ($afterStats.ExitCode -ne 0) { throw 'Final species statistics failed' }

        if ($created -gt 0) {
            $sync = Invoke-LoggedPython -Arguments @(
                '-m', 'scripts.sync_local_to_remote', '--migrate-remote'
            ) -Label 'sync_local_to_remote'
            if ($sync.ExitCode -ne 0) { throw 'Remote backup, migration, or synchronization failed' }
        }
        else {
            Write-RunLog 'remote_sync=SKIPPED reason=created_zero'
        }
        Write-RunLog "run_success created=$created"
    }
    finally {
        Pop-Location
    }
    exit 0
}
catch {
    Write-RunLog "run_failed reason=$($_.Exception.Message)"
    exit 1
}
