. "$PSScriptRoot/lib.ps1"
$e = (Uniq) + '@x.com'; $null = Req POST '/api/register' ('{"name":"Cart","email":"'+$e+'","password":"Password1!"}') -Quiet; $tok = Login $e 'Password1!'
Title 'BUG-B1-03' 'Non-existent product id can be added to cart'
Note 'Expected 404/400 for product id 99999'
$null = Req GET '/api/products/99999'
$null = Req POST '/api/cart' '{"id":99999,"name":"Ghost","price":5,"quantity":1}' $tok
$null = Req GET '/api/cart' $null $tok
