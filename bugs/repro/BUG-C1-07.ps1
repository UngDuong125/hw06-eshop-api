. "$PSScriptRoot/lib.ps1"
$adm = Login 'admin@eshop.com' 'Admin123!'
Title 'BUG-C1-07' 'Duplicate products allowed and names not trimmed'
Note 'Expected: 409 for the duplicate; name trimmed'
$a = Req POST '/api/products' '{"name":"Dup product","price":1,"category_id":1}' $adm
$b = Req POST '/api/products' '{"name":"Dup product","price":1,"category_id":1}' $adm
$c = Req POST '/api/products' '{"name":"   Trim  ","price":1,"category_id":1}' $adm
$null = Req GET ('/api/products/' + $c.Json.id)
foreach ($i in @($a.Json.id, $b.Json.id, $c.Json.id)) { if ($i) { $null = Req DELETE ('/api/products/' + $i) $null $adm -Quiet } }
