. "$PSScriptRoot/lib.ps1"
Title 'BUG-A1-07' 'Missing/wrong-type body -> 500 with stack trace (info disclosure)'
Note 'Expected 400 JSON error, no stack trace'
$null = Req POST '/api/register' $null $null 'application/json' 900
$null = Req POST '/api/register' 'name=A&email=a@b.com' $null 'text/plain' 900
