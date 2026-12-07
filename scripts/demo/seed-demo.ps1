param(
    [switch]$Reset,
    [string]$FixedNow = "2026-10-31T10:00:00+08:00"
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "../..")).Path
$backendRoot = Join-Path $repoRoot "backend"

if (-not $env:TEST_DATABASE_URL) {
    $envFile = Join-Path $repoRoot ".env"
    if (Test-Path -LiteralPath $envFile) {
        $line = Get-Content -LiteralPath $envFile | Where-Object { $_ -match '^\s*TEST_DATABASE_URL\s*=' } | Select-Object -First 1
        if ($line -match '^\s*TEST_DATABASE_URL\s*=\s*["'']?(.*?)["'']?\s*$') {
            $env:TEST_DATABASE_URL = $Matches[1]
        }
    }
}

if (-not $env:TEST_DATABASE_URL) {
    throw "TEST_DATABASE_URL is required. Set it to a disposable PostgreSQL database ending in _test."
}

try {
    $target = [Uri]$env:TEST_DATABASE_URL
    $databaseName = [Uri]::UnescapeDataString($target.AbsolutePath.TrimStart('/'))
} catch {
    throw "TEST_DATABASE_URL must be a valid PostgreSQL URL."
}
if (-not $databaseName.EndsWith("_test", [StringComparison]::OrdinalIgnoreCase)) {
    throw "Refusing database '$databaseName': the target name must end in _test."
}

# Both CLI commands read DATABASE_URL; set it to the checked target explicitly.
$env:DATABASE_URL = $env:TEST_DATABASE_URL
$env:APP_ENV = "test"
$env:APP_FIXED_NOW = $FixedNow

Push-Location $backendRoot
try {
    & uv run alembic upgrade head
    if ($LASTEXITCODE -ne 0) { throw "Alembic migration failed with exit code $LASTEXITCODE." }

    $uvArgs = @("run", "python", "-m", "app.cli", "seed-demo")
    if ($Reset) { $uvArgs += "--reset" }
    & uv @uvArgs
    if ($LASTEXITCODE -ne 0) { throw "seed-demo failed with exit code $LASTEXITCODE." }
} finally {
    Pop-Location
}
