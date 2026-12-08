. "$PSScriptRoot/lib.ps1"
Title 'BUG-A1-02' 'No email format validation'
Note 'Expected 400 (FR-01: email must match user@domain.com)'
$null = Req POST '/api/register' ('{"name":"A","email":"userdomain'+(Uniq)+'.com","password":"Password1!"}')
$null = Req POST '/api/register' ('{"name":"A","email":"a'+(Uniq)+'@","password":"Password1!"}')
$null = Req POST '/api/register' ('{"name":"A","email":"has space'+(Uniq)+'@x.com","password":"Password1!"}')
