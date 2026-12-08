. "$PSScriptRoot/lib.ps1"
Title 'BUG-C1-10' 'SQL injection in GET /api/products?search='
Note 'Single quote breaks the query (expected: 200 with empty list, parameterized SQL - SEC-05)'
$null = Req GET "/api/products?search=%27"
Note 'Tautology payload returns the whole catalog:'
$r = Req GET "/api/products?search=%27%20OR%201%3D1%20--%20" $null $null 'application/json' 300
