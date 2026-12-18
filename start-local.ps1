# Start DynamoDB Local (in-memory, :8000) in its own window, create the Alerts table, run dev_server.py here.
# Every run gives a clean empty table (any DynamoDB Local already on :8000 is stopped first).
# Run from anywhere:  powershell -ExecutionPolicy Bypass -File .\start-local.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$env:AWS_ACCESS_KEY_ID = "dummy"; $env:AWS_SECRET_ACCESS_KEY = "dummy"; $env:AWS_DEFAULT_REGION = "us-east-1"

# Clean slate: stop whatever listens on 8000 and 3000 (old DynamoDB Local, old API), so the table is empty.
Get-NetTCPConnection -LocalPort 8000,3000 -State Listen -ErrorAction SilentlyContinue |
    ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 1

$ddb = ".dynamodb-local/ddb"
$args8000 = "'-Djava.library.path=$ddb/DynamoDBLocal_lib' -jar $ddb/DynamoDBLocal.jar -sharedDb -inMemory -port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$PSScriptRoot'; java $args8000"

Write-Host "Waiting for DynamoDB Local on :8000 ..."
$up = $false
for ($i = 0; $i -lt 60 -and -not $up; $i++) {
    $up = (Test-NetConnection 127.0.0.1 -Port 8000 -WarningAction SilentlyContinue).TcpTestSucceeded
    if (-not $up) { Start-Sleep -Milliseconds 500 }
}
if (-not $up) { throw "DynamoDB Local did not start on :8000" }

aws dynamodb create-table --endpoint-url http://localhost:8000 --table-name Alerts --billing-mode PAY_PER_REQUEST --attribute-definitions AttributeName=ticket_id,AttributeType=S --key-schema AttributeName=ticket_id,KeyType=HASH --no-cli-pager | Out-Null
Write-Host "Table Alerts created (empty). Starting API on http://127.0.0.1:3000 ..."
python dev_server.py
