# Single-command launcher for BOTH Frontend (port 3000) and Backend (port 8000)
# Usage in VS Code terminal: .\start.ps1

param(
    [int]$FrontendPort = 3000,
    [int]$BackendPort = 8000
)

$RootDir = $PSScriptRoot
$FrontendFile = Join-Path $RootDir "index.html"
$BackendDashboard = Join-Path $RootDir "backend_dashboard.html"
$AnalysisJsonPath = Join-Path $RootDir "backend_analysis.json"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  LACPS - Starting Frontend & Backend Servers..." -ForegroundColor Cyan
Write-Host "  Frontend : http://localhost:$FrontendPort/" -ForegroundColor Green
Write-Host "  Backend  : http://localhost:$BackendPort/" -ForegroundColor Green
Write-Host "  Press Ctrl+C to stop both servers." -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Cyan

# Start Backend in a background PowerShell job
$backendJob = Start-Job -ScriptBlock {
    param($Port, $DashboardPath, $JsonPath)

    $listener = New-Object System.Net.HttpListener
    $listener.Prefixes.Add("http://localhost:${Port}/")
    $listener.Start()

    $analysisJson = if (Test-Path $JsonPath) { Get-Content -Raw -Path $JsonPath -Encoding utf8 } else { "{}" }

    while ($listener.IsListening) {
        try {
            $context = $listener.GetContext()
            $request = $context.Request
            $response = $context.Response

            $response.Headers.Add("Access-Control-Allow-Origin", "*")
            $response.Headers.Add("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            $response.Headers.Add("Access-Control-Allow-Headers", "Content-Type, Authorization")

            if ($request.HttpMethod -eq "OPTIONS") {
                $response.StatusCode = 200
                $response.Close()
                continue
            }

            $path = $request.Url.AbsolutePath

            if ($path -eq "/" -or $path -eq "/docs") {
                $response.ContentType = "text/html; charset=utf-8"
                $buffer = [System.IO.File]::ReadAllBytes($DashboardPath)
            }
            elseif ($path -eq "/api/health") {
                $response.ContentType = "application/json; charset=utf-8"
                $json = @{ status = "healthy"; timestamp = (Get-Date).ToString("o"); service = "LACPS ML Engine" } | ConvertTo-Json
                $buffer = [System.Text.Encoding]::UTF8.GetBytes($json)
            }
            elseif ($path -eq "/api/features") {
                $response.ContentType = "application/json; charset=utf-8"
                $json = @{ count = 17; features = @('land_type','area_hectares','num_owners','dispute_flag','encumbrance_flag','mutation_pending','days_since_notification','days_to_award','compensation_offered_lakh','market_value_ratio','num_hearings','objections_filed','rehabilitation_score','digitization_level','survey_completion_pct','consent_obtained_pct','delay_days') } | ConvertTo-Json
                $buffer = [System.Text.Encoding]::UTF8.GetBytes($json)
            }
            elseif ($path -eq "/api/analyze") {
                $response.ContentType = "application/json; charset=utf-8"
                $buffer = [System.Text.Encoding]::UTF8.GetBytes($analysisJson)
            }
            elseif ($path -eq "/api/dataset-preview") {
                $response.ContentType = "application/json; charset=utf-8"
                $records = 1..10 | ForEach-Object {
                    @{ parcel_id = "DILRMP-IN-$_"; land_type = ($_ % 5); area_hectares = [math]::Round(2.5 + ($_ * 1.8), 2); num_owners = (1 + ($_ % 7)); dispute_flag = if ($_ % 2 -eq 0) { 1 } else { 0 }; delay_days = (25 + $_ * 22) }
                }
                $json = @{ preview_count = 10; data = $records } | ConvertTo-Json
                $buffer = [System.Text.Encoding]::UTF8.GetBytes($json)
            }
            else {
                $response.StatusCode = 404
                $response.ContentType = "application/json; charset=utf-8"
                $json = @{ error = "Endpoint not found"; path = $path } | ConvertTo-Json
                $buffer = [System.Text.Encoding]::UTF8.GetBytes($json)
            }

            $response.ContentLength64 = $buffer.Length
            $response.OutputStream.Write($buffer, 0, $buffer.Length)
            $response.OutputStream.Close()
        } catch {}
    }
} -ArgumentList $BackendPort, $BackendDashboard, $AnalysisJsonPath

# Start Frontend on the main thread
$frontendListener = New-Object System.Net.HttpListener
$frontendListener.Prefixes.Add("http://localhost:${FrontendPort}/")

try {
    $frontendListener.Start()
    Start-Process "http://localhost:${FrontendPort}/"
    Start-Process "http://localhost:${BackendPort}/"

    while ($frontendListener.IsListening) {
        $context = $frontendListener.GetContext()
        $response = $context.Response
        $response.Headers.Add("Access-Control-Allow-Origin", "*")
        $response.ContentType = "text/html; charset=utf-8"
        $buffer = [System.IO.File]::ReadAllBytes($FrontendFile)
        $response.ContentLength64 = $buffer.Length
        $response.OutputStream.Write($buffer, 0, $buffer.Length)
        $response.OutputStream.Close()
    }
}
finally {
    if ($frontendListener.IsListening) { $frontendListener.Stop() }
    Stop-Job $backendJob -ErrorAction SilentlyContinue
    Remove-Job $backendJob -Force -ErrorAction SilentlyContinue
    Write-Host "Both servers stopped." -ForegroundColor Yellow
}
