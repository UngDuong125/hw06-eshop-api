. "$PSScriptRoot/lib.ps1"
Title 'BUG-A1-01' 'Register accepts missing/empty name, email, password'
Note 'Expected 400 (FR-01: name, email, password mandatory)'
$null = Req POST '/api/register' '{}'
$null = Req POST '/api/register' '{"name":"","email":"","password":""}'
