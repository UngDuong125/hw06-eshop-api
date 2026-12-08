. "$PSScriptRoot/lib.ps1"
$e = (Uniq) + '@x.com'; $null = Req POST '/api/register' ('{"name":"Cart","email":"'+$e+'","password":"Password1!"}') -Quiet; $tok = Login $e 'Password1!'
Title 'BUG-B1-01' 'Cart accepts any body (no validation)'
Note 'Expected 400 for empty body / invalid id / negative quantity'
$null = Req POST '/api/cart' '{}' $tok
$null = Req POST '/api/cart' '{"id":"abc","quantity":-5}' $tok
$null = Req GET '/api/cart' $null $tok
