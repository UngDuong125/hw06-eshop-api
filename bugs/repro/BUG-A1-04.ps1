. "$PSScriptRoot/lib.ps1"
Title 'BUG-A1-04' 'Duplicate emails allowed'
Note 'Expected 409/400 on second registration (FR-01: email unique). Seeded admin email registered twice:'
$null = Req POST '/api/register' '{"name":"Dup","email":"admin@eshop.com","password":"Password1!"}'
$null = Req POST '/api/register' '{"name":"Dup","email":"admin@eshop.com","password":"Password1!"}'
Note 'Case variant of the seeded customer email:'
$null = Req POST '/api/register' '{"name":"Dup","email":"TEST@ESHOP.COM","password":"Password1!"}'
