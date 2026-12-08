. "$PSScriptRoot/lib.ps1"
$adm = Login 'admin@eshop.com' 'Admin123!'
Title 'BUG-C1-06' 'PUT and DELETE /api/products/:id work without any token'
$a = Req POST '/api/products' '{"name":"Victim product","price":100,"category_id":1}' $adm -Quiet
Note ("Product " + $a.Json.id + " created by admin. Now anonymous requests (expected 401):")
$null = Req PUT ('/api/products/' + $a.Json.id) '{"name":"Hacked","price":1,"category_id":1}'
$null = Req GET ('/api/products/' + $a.Json.id)
$null = Req DELETE ('/api/products/' + $a.Json.id)
$null = Req GET ('/api/products/' + $a.Json.id)
