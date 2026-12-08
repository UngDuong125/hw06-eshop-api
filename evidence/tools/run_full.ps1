Write-Host "PS> newman run postman/eshop-api.postman_collection.json -e postman/local.postman_environment.json --folder '00 Setup' --folder 'API1 - POST /api/register' --folder 'API2 - POST /api/cart' --folder 'API3 - POST /api/products' -r cli" -ForegroundColor Yellow
newman run postman/eshop-api.postman_collection.json -e postman/local.postman_environment.json --folder '00 Setup' --folder 'API1 - POST /api/register' --folder 'API2 - POST /api/cart' --folder 'API3 - POST /api/products' -r cli --reporter-cli-no-failures 2>$null
Write-Host "PS> hostname; whoami; Get-Date" -ForegroundColor Yellow
hostname; whoami; Get-Date
