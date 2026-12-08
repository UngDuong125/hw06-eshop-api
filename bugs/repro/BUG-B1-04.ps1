. "$PSScriptRoot/lib.ps1"
$e = (Uniq) + '@x.com'; $null = Req POST '/api/register' ('{"name":"Cart","email":"'+$e+'","password":"Password1!"}') -Quiet; $tok = Login $e 'Password1!'
Title 'BUG-B1-04' 'Same product added twice -> two lines instead of quantity 2'
$null = Req POST '/api/cart' '{"id":3,"name":"p3","price":1,"quantity":1}' $tok
$null = Req POST '/api/cart' '{"id":3,"name":"p3","price":1,"quantity":1}' $tok
Note 'Expected: one line for id 3 with quantity 2'
$null = Req GET '/api/cart' $null $tok
