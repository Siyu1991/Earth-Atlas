[CmdletBinding()]
param(
    [ValidateRange(1, 500)]
    [int]$SpeciesLimit = 10,

    [ValidateRange(30, 200)]
    [int]$ImagesPerSpecies = 30,

    [switch]$PreflightOnly
)

$ErrorActionPreference = 'Stop'
$backendDir = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$projectRoot = (Resolve-Path (Join-Path $backendDir '..')).Path
$pythonExe = Join-Path $backendDir '.venv\Scripts\python.exe'
$envFile = Join-Path $backendDir '.env'
$gitignoreFile = Join-Path $projectRoot '.gitignore'
$resourcePicDir = Join-Path $projectRoot 'resource_pic'
$logDir = Join-Path $projectRoot 'tmp\species-images\logs'
$timestamp = Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$script:logPath = Join-Path $logDir "images_windows_$timestamp.log"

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

try {
    Write-RunLog "run_start log=$script:logPath"
    if (-not (Test-Path -LiteralPath $pythonExe -PathType Leaf)) {
        throw 'Required backend virtualenv Python is missing'
    }
    if (-not (Test-Path -LiteralPath $envFile -PathType Leaf)) {
        throw 'backend/.env is missing'
    }
    if (-not (Test-Path -LiteralPath $gitignoreFile -PathType Leaf)) {
        throw '.gitignore is missing'
    }

    $databaseUrl = Read-DotEnvValue -Name 'DATABASE_URL'
    $databaseHost = Get-DatabaseHost -DatabaseUrl $databaseUrl
    if (-not $databaseUrl -or $databaseHost -notin @('localhost', '127.0.0.1', '::1')) {
        throw 'DATABASE_URL must point to localhost'
    }
    if (-not (Read-DotEnvValue -Name 'BHL_API_KEY')) {
        throw 'BHL_API_KEY must be configured'
    }
    if (-not (Select-String -LiteralPath $gitignoreFile -Pattern '^/resource_pic/$' -Quiet)) {
        throw 'resource_pic must be ignored by the project .gitignore'
    }
    New-Item -ItemType Directory -Path $resourcePicDir -Force | Out-Null
    Write-RunLog 'configuration_check=OK database=local bhl=configured resource_pic=ignored secrets=redacted'

    Push-Location $backendDir
    try {
        if ($PreflightOnly) {
            $help = Invoke-LoggedPython -Arguments @(
                '-m', 'scripts.download_species_images', '--help'
            ) -Label 'image_collector_preflight'
            if ($help.ExitCode -ne 0) { throw 'Image collector preflight failed' }
            Write-RunLog 'preflight_only=OK'
            exit 0
        }

        $download = Invoke-LoggedPython -Arguments @(
            '-m', 'scripts.download_species_images',
            '--limit', [string]$SpeciesLimit,
            '--images-per-species', [string]$ImagesPerSpecies
        ) -Label 'download_species_images'
        if ($download.ExitCode -ne 0) {
            throw "Image collection failed exit_code=$($download.ExitCode)"
        }
        Write-RunLog "run_success species_limit=$SpeciesLimit images_per_species=$ImagesPerSpecies"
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
