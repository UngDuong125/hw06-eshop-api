. "$PSScriptRoot/lib.ps1"
$adm = Login 'admin@eshop.com' 'Admin123!'
Title 'BUG-C1-05' 'Stored XSS in product name/description'
$a = Req POST '/api/products' '{"name":"<script>alert(1)</script>","price":1,"category_id":1,"description":"<img src=x onerror=alert(1)>"}' $adm
Note 'Expected: escaped / rejected. GET returns raw markup:'
$null = Req GET ('/api/products/' + $a.Json.id)
if ($a.Json.id) { $null = Req DELETE ('/api/products/' + $a.Json.id) $null $adm -Quiet }
