. "$PSScriptRoot/lib.ps1"
Title 'BUG-A1-06' 'Stored XSS: <script> in name stored unmodified'
Note 'Expected: rejected or HTML-escaped (SEC-04)'
$e = (Uniq) + '@x.com'
$null = Req POST '/api/register' ('{"name":"<script>alert(1)</script>","email":"'+$e+'","password":"Password1!"}')
$null = Req POST '/api/login' ('{"email":"'+$e+'","password":"Password1!"}')
