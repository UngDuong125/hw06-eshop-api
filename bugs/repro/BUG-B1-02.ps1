. "$PSScriptRoot/lib.ps1"
$e = (Uniq) + '@x.com'; $null = Req POST '/api/register' ('{"name":"Cart","email":"'+$e+'","password":"Password1!"}') -Quiet; $tok = Login $e 'Password1!'
Title 'BUG-B1-02' 'Client-supplied price trusted (price tampering)'
Note 'Catalog price of product 1:'
$null = Req GET '/api/products/1'
Note 'Expected: server uses catalog price / rejects client price'
$null = Req POST '/api/cart' '{"id":1,"name":"iPhone 15 Pro Max","price":1,"quantity":1}' $tok
$null = Req GET '/api/cart' $null $tok
