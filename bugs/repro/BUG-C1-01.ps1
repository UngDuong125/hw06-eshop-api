. "$PSScriptRoot/lib.ps1"
Title 'BUG-C1-01' 'POST /api/products requires no authentication'
Note 'Expected 401: no Authorization header'
$r1 = Req POST '/api/products' '{"name":"NoAuth product","price":1,"category_id":1}'
Note 'Expected 401: forged token'
$r2 = Req POST '/api/products' '{"name":"Forged-token product","price":1,"category_id":1}' 'forged.invalid.token'
$null = Req GET ('/api/products/' + $r1.Json.id)
foreach ($i in @($r1.Json.id, $r2.Json.id)) { if ($i) { $null = Req DELETE ('/api/products/' + $i) -Quiet } }
