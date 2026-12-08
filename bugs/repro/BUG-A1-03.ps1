. "$PSScriptRoot/lib.ps1"
Title 'BUG-A1-03' 'Password policy not enforced'
Note 'Expected 400 (FR-01: >=8 chars, 1 upper, 1 lower, 1 digit, 1 special)'
$null = Req POST '/api/register' ('{"name":"A","email":"'+(Uniq)+'@x.com","password":"a"}')
$null = Req POST '/api/register' ('{"name":"A","email":"'+(Uniq)+'@x.com","password":"Abc12!x"}')
$null = Req POST '/api/register' ('{"name":"A","email":"'+(Uniq)+'@x.com","password":"password"}')
