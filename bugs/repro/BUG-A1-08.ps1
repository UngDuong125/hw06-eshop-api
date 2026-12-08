. "$PSScriptRoot/lib.ps1"
Title 'BUG-A1-08' 'No rate limiting on registration'
Note 'Expected: 429 after a few rapid requests. Sending 30 POST /api/register back-to-back:'
$codes = @(); 1..30 | ForEach-Object { $codes += (Req POST '/api/register' ('{"name":"Rate","email":"'+(Uniq)+'@x.com","password":"Password1!"}') -Quiet).Code }
Write-Host ""; Write-Host ("< status codes: " + ($codes -join ' ')) -ForegroundColor Green
Write-Host ("  " + ($codes | Group-Object | ForEach-Object { "$($_.Count) x HTTP $($_.Name)" }) -join ', ')
