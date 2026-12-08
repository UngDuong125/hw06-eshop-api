. "$PSScriptRoot/lib.ps1"
$e = (Uniq) + '@x.com'; $null = Req POST '/api/register' ('{"name":"Cart","email":"'+$e+'","password":"Password1!"}') -Quiet; $tok = Login $e 'Password1!'
Title 'BUG-B1-07' 'No cart size/rate limit; malformed JSON -> HTML error page'
Note 'Sending 150 POST /api/cart back-to-back (expected: limit / 429 at some point)'
$codes = @(); 1..150 | ForEach-Object { $codes += (Req POST '/api/cart' '{"id":1,"name":"x","price":1,"quantity":1}' $tok -Quiet).Code }
Write-Host ("< " + ($codes | Group-Object | ForEach-Object { "$($_.Count) x HTTP $($_.Name)" }) -join ', ') -ForegroundColor Green
Note 'Malformed JSON body (expected: JSON error body)'
$null = Req POST '/api/cart' '{"id":1,' $tok 'application/json' 600
