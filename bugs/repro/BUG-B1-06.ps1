. "$PSScriptRoot/lib.ps1"
$e = (Uniq) + '@x.com'; $null = Req POST '/api/register' ('{"name":"Cart","email":"'+$e+'","password":"Password1!"}') -Quiet; $tok = Login $e 'Password1!'
Title 'BUG-B1-06' 'JWT of a deleted user still accepted'
$adm = Login 'admin@eshop.com' 'Admin123!'
$me = Req GET '/api/users/me' $null $tok -Quiet
Note ("Admin deletes user id " + $me.Json.id + " (" + $e + ")")
$null = Req DELETE ('/api/admin/users/' + $me.Json.id) $null $adm
Note 'Expected 401: the deleted user old token is used again'
$null = Req POST '/api/cart' '{"id":1,"name":"x","price":1,"quantity":1}' $tok
