. "$PSScriptRoot/lib.ps1"
$e = (Uniq) + '@x.com'; $null = Req POST '/api/register' ('{"name":"Cart","email":"'+$e+'","password":"Password1!"}') -Quiet; $tok = Login $e 'Password1!'
Title 'BUG-B1-05' 'Stored XSS + arbitrary extra fields persisted in cart'
$null = Req POST '/api/cart' '{"id":1,"name":"<img src=x onerror=alert(1)>","price":1,"quantity":1,"discount":100}' $tok
Note 'Expected: name escaped/ignored, unknown field "discount" dropped'
$null = Req GET '/api/cart' $null $tok
