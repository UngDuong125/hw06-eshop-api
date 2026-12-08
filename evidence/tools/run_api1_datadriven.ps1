Write-Host "PS> newman run postman/eshop-api.postman_collection.json -e postman/local.postman_environment.json --folder 'API1 data-driven (run with -d postman/data/register.csv)' -d postman/data/register.csv -r cli" -ForegroundColor Yellow
newman run postman/eshop-api.postman_collection.json -e postman/local.postman_environment.json --folder 'API1 data-driven (run with -d postman/data/register.csv)' -d postman/data/register.csv -r cli --reporter-cli-no-failures 2>$null
Write-Host "PS> hostname; whoami; Get-Date" -ForegroundColor Yellow
hostname; whoami; Get-Date
