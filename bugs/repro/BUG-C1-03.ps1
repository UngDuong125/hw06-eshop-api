. "$PSScriptRoot/lib.ps1"
$adm = Login 'admin@eshop.com' 'Admin123!'
Title 'BUG-C1-03' 'No input validation on name/price/category_id'
Note 'Expected 400 for each request (admin token)'
$a = Req POST '/api/products' '{}' $adm
$b = Req POST '/api/products' '{"name":"","price":-1,"category_id":9999}' $adm
$c = Req POST '/api/products' '{"name":"Bad price","price":"abc","category_id":1}' $adm
$null = Req GET ('/api/products/' + $b.Json.id)
foreach ($i in @($a.Json.id, $b.Json.id, $c.Json.id)) { if ($i) { $null = Req DELETE ('/api/products/' + $i) $null $adm -Quiet } }
