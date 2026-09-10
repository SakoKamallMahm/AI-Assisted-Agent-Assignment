$ErrorActionPreference = "Stop"

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "Docker Desktop is required to start Redis. Install Docker Desktop, then run this script again."
}

docker compose up -d redis
if ($LASTEXITCODE -ne 0) {
    throw "Docker could not start Redis. Check Docker Desktop and try again."
}

$ready = $false
for ($attempt = 1; $attempt -le 15; $attempt++) {
    $connection = Test-NetConnection -ComputerName localhost -Port 6379 -WarningAction SilentlyContinue
    if ($connection.TcpTestSucceeded) {
        $ready = $true
        break
    }
    Start-Sleep -Seconds 1
}

if (-not $ready) {
    throw "Redis container started, but localhost:6379 is not reachable."
}

Write-Host "Redis is running on localhost:6379."
