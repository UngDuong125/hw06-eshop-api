# Minimal raw HTTP helper for bug reproduction screenshots (real requests to the local SUT)
$Base = 'http://localhost:3000'
function Req([string]$Method, [string]$Path, [string]$Body = $null, [string]$Token = $null, [string]$Ct = 'application/json', [int]$Max = 700, [switch]$Quiet) {
  $url = "$Base$Path"
  if (-not $Quiet) {
    Write-Host ""
    Write-Host ("> {0} {1}" -f $Method, $url) -ForegroundColor Yellow
    Write-Host ("  X-Student-Id: 23120034" + $(if ($Token) { "   Authorization: Bearer " + $Token.Substring(0, [Math]::Min(20, $Token.Length)) + '...' } else { '' }) + $(if ($Body -ne $null -and $Body -ne '') { "   Content-Type: $Ct" } else { '' })) -ForegroundColor DarkYellow
    if ($Body) { $b = if ($Body.Length -gt 200) { $Body.Substring(0, 200) + "... (" + $Body.Length + " chars)" } else { $Body }; Write-Host "  $b" -ForegroundColor DarkYellow }
  }
  $r = [Net.HttpWebRequest]::Create($url); $r.Method = $Method
  $r.Headers.Add('X-Student-Id', '23120034')
  if ($Token) { $r.Headers.Add('Authorization', "Bearer $Token") }
  if ($Body -ne $null -and $Body -ne '') { $r.ContentType = $Ct; $bytes = [Text.Encoding]::UTF8.GetBytes($Body); $s = $r.GetRequestStream(); $s.Write($bytes, 0, $bytes.Length); $s.Close() }
  elseif ($Method -ne 'GET' -and $Method -ne 'DELETE') { $r.ContentLength = 0 }
  try { $resp = $r.GetResponse() } catch [Net.WebException] { $resp = $_.Exception.Response }
  $code = [int]$resp.StatusCode; $txt = (New-Object IO.StreamReader($resp.GetResponseStream(), [Text.Encoding]::UTF8)).ReadToEnd(); $ctype = $resp.ContentType; $resp.Close()
  if (-not $Quiet) {
    $col = if ($code -ge 500) { 'Red' } elseif ($code -ge 400) { 'Magenta' } else { 'Green' }
    Write-Host ("< HTTP {0} {1}   ({2})" -f $code, $resp.StatusDescription, $ctype) -ForegroundColor $col
    $t = if ($txt.Length -gt $Max) { $txt.Substring(0, $Max) + " ...[truncated]" } else { $txt }
    Write-Host "  $t"
  }
  return [pscustomobject]@{ Code = $code; Body = $txt; Json = $(try { $txt | ConvertFrom-Json } catch { $null }) }
}
function Login($email, $pw) { (Req POST '/api/login' (@{ email = $email; password = $pw } | ConvertTo-Json -Compress) -Quiet).Json.token }
function Uniq { 'bug' + [guid]::NewGuid().ToString('N').Substring(0, 8) }
function Title($id, $t) { Write-Host ("=== {0}: {1}" -f $id, $t) -ForegroundColor Cyan; Write-Host ("    SUT http://localhost:3000 | host {0} | {1}" -f (hostname), (Get-Date)) -ForegroundColor DarkCyan }
function Note($t) { Write-Host ""; Write-Host "# $t" -ForegroundColor Cyan }
