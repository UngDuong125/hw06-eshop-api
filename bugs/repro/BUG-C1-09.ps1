. "$PSScriptRoot/lib.ps1"
$adm = Login 'admin@eshop.com' 'Admin123!'
Title 'BUG-C1-09' 'Malformed JSON / text/plain body -> HTML error pages'
Note 'Expected 400 JSON error'
$null = Req POST '/api/products' 'name=X&price=1' $adm 'text/plain' 700
$null = Req POST '/api/products' '{"name":"X",' $adm 'application/json' 500
