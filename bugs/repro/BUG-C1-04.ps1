. "$PSScriptRoot/lib.ps1"
$adm = Login 'admin@eshop.com' 'Admin123!'
Title 'BUG-C1-04' 'imageUrl not validated'
Note 'Expected 400 for non-URL / javascript: URL'
$a = Req POST '/api/products' '{"name":"Img1","price":1,"category_id":1,"imageUrl":"javascript:alert(1)"}' $adm
$b = Req POST '/api/products' '{"name":"Img2","price":1,"category_id":1,"imageUrl":"not a url"}' $adm
$null = Req GET ('/api/products/' + $a.Json.id)
foreach ($i in @($a.Json.id, $b.Json.id)) { if ($i) { $null = Req DELETE ('/api/products/' + $i) $null $adm -Quiet } }
