. "$PSScriptRoot/lib.ps1"
Title 'BUG-C1-02' 'Customer token can create products (no role check)'
$tok = Login 'test@eshop.com' 'Test1234!'
Note 'Logged in as customer test@eshop.com (role=user). Expected 403:'
$r = Req POST '/api/products' '{"name":"Customer-made product","price":1,"category_id":1}' $tok
if ($r.Json.id) { $null = Req DELETE ('/api/products/' + $r.Json.id) -Quiet }
