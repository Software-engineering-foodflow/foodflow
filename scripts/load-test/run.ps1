param(
    [Parameter(Mandatory = $true)]
    [string] $OutputDirectory,
    [switch] $SmokeOnly,
    [switch] $CapacityOnly,
    [switch] $AscendingOnly,
    [switch] $ObservationOnly
)

$ErrorActionPreference = 'Stop'
foreach ($name in @('LOAD_ADMIN_USER', 'LOAD_ADMIN_PASSWORD', 'LOAD_STAFF_PASSWORD')) {
    if (-not [Environment]::GetEnvironmentVariable($name)) {
        throw "Set $name before running k6."
    }
}

$scripts = (Resolve-Path $PSScriptRoot).Path
$results = (New-Item -ItemType Directory -Force -Path $OutputDirectory).FullName
$k6Image = 'grafana/k6:1.6.1'
$acceptanceFailed = $false

function Invoke-Scenario($Name, $Mode, $Vus, $Duration, $Acceptance) {
    $summary = Join-Path $results "$Name.json"
    if (Test-Path -LiteralPath $summary) {
        throw "Summary already exists at $summary. Choose a new output directory."
    }
    Write-Host "$(Get-Date -Format o) $Name"
    docker run --rm --network foodflow-load_default `
        --mount "type=bind,source=$scripts,target=/scripts,readonly" `
        --mount "type=bind,source=$results,target=/results" `
        -e LOAD_ADMIN_USER -e LOAD_ADMIN_PASSWORD -e LOAD_STAFF_PASSWORD `
        -e "LOAD_MODE=$Mode" -e "LOAD_VUS=$Vus" -e "LOAD_DURATION=$Duration" `
        -e "LOAD_ACCEPTANCE=$Acceptance" -e LOAD_THINK_SECONDS=1 `
        -e "LOAD_SUMMARY=/results/$Name.json" $k6Image run --quiet /scripts/nfr07.js
    $code = $LASTEXITCODE
    Add-Content -Encoding UTF8 -Path (Join-Path $results 'run-status.tsv') -Value "$Name`t$code"
    # k6 returns 99 for missed thresholds. Continue so the rest of the evidence is collected.
    if (($code -ne 0 -and $code -ne 99) -or -not (Test-Path -LiteralPath $summary)) {
        throw "k6 did not finish $Name (exit $code)."
    }
    if ($Mode -eq 'smoke' -and $code -ne 0) {
        throw 'Smoke failed. Inspect the summary before applying load.'
    }
    if ($Acceptance -eq 1 -and $code -eq 99) {
        $script:acceptanceFailed = $true
    }
}

function Save-StockCheck($Name) {
    # Windows PowerShell can wrap redirected native stderr in ErrorRecord objects.
    $ErrorActionPreference = 'Continue'
    $check = docker exec foodflow-load-api /venv/bin/python -m app.cli verify-stock 2>&1
    $code = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    $lines = @($check | ForEach-Object { $_.ToString() })
    $lines | Write-Host
    Set-Content -Encoding UTF8 -Path (Join-Path $results "$Name.txt") -Value ($lines + "exit $code")
    if ($code -ne 0) {
        throw "Stock check failed (exit $code)."
    }
}

if ($CapacityOnly -or $AscendingOnly) {
    if ($SmokeOnly -or $ObservationOnly -or ($CapacityOnly -and $AscendingOnly)) {
        throw 'Use -CapacityOnly or -AscendingOnly alone.'
    }
    $levels = if ($AscendingOnly) { @(50, 75, 100, 150, 200) } else { @(100, 75, 50) }
    Invoke-Scenario 'smoke-2vu' 'smoke' 2 '15s' 0
    Save-StockCheck 'verify-2'
    foreach ($vus in $levels) {
        $name = "mixed-${vus}vu"
        Invoke-Scenario $name 'mixed' $vus '3m' 0
        Save-StockCheck "verify-$vus"
        $metrics = (Get-Content -Raw (Join-Path $results "$name.json") | ConvertFrom-Json).metrics
        if ($metrics.query_requests.values.count -lt 1 -or
            $null -eq $metrics.query_duration.values.'p(95)' -or
            $metrics.query_duration.values.'p(95)' -gt 3000 -or
            $null -eq $metrics.load_failed.values.rate -or
            $metrics.load_failed.values.rate -ge 0.01 -or
            $metrics.issue_successes.values.count -lt 1 -or
            $metrics.waste_successes.values.count -lt 1 -or
            $metrics.issue_5xx.values.count -ne 0 -or
            $metrics.waste_5xx.values.count -ne 0) {
            Write-Warning "$name missed the capacity target."
            $acceptanceFailed = $true
        }
    }
    if ($acceptanceFailed) { exit 99 }
    return
}

if (-not $ObservationOnly) {
    Invoke-Scenario 'smoke' 'smoke' 2 '15s' 0
    if ($SmokeOnly) { return }

    Invoke-Scenario 'overview-10vu' 'overview' 10 '3m' 1
    Invoke-Scenario 'history-10vu' 'history' 10 '3m' 1
    Invoke-Scenario 'alerts-10vu' 'alerts' 10 '3m' 1
    Invoke-Scenario 'mixed-10vu' 'mixed' 10 '3m' 1
    Save-StockCheck 'verify-stock-after-mixed'
    foreach ($vus in @(50, 100, 200)) {
        Invoke-Scenario "mixed-${vus}vu" 'mixed' $vus '3m' 0
    }
    Save-StockCheck 'verify-stock-after-staircase'
}
Invoke-Scenario 'issue-baseline' 'issue-baseline' 1 '3m' 0
Invoke-Scenario 'account-overlap' 'account-overlap' 2 '3m' 0
Save-StockCheck 'verify-stock-final'
if ($acceptanceFailed) {
    Write-Host 'One or more acceptance thresholds failed. See run-status.tsv and the summaries.'
    exit 99
}
