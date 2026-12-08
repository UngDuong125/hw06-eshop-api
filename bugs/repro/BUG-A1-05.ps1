. "$PSScriptRoot/lib.ps1"
Title 'BUG-A1-05' 'Plaintext password stored and returned'
Note 'Expected: password never returned, stored hashed (SEC-01)'
$e = (Uniq) + '@x.com'
$null = Req POST '/api/register' ('{"name":"Plain","email":"'+$e+'","password":"Password1!"}')
$l = Req POST '/api/login' ('{"email":"'+$e+'","password":"Password1!"}')
$null = Req GET '/api/users/me' $null $l.Json.token
