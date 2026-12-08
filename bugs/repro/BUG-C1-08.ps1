. "$PSScriptRoot/lib.ps1"
Title 'BUG-C1-08' 'GET /api/products/:id: price as string for even ids; 200 {} for missing id'
Note 'Odd id - price is a number:'
$null = Req GET '/api/products/1'
Note 'Even id - price is a string (expected number):'
$null = Req GET '/api/products/2'
Note 'Non-existent id (expected 404):'
$null = Req GET '/api/products/99999'
