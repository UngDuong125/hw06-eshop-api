Write-Host "PS> gh run view 47636936388 --repo UngDuong125/hw06-eshop-api" -ForegroundColor Yellow
gh run view 47636936388 --repo UngDuong125/hw06-eshop-api
Write-Host "PS> gh run view 47636936388 --repo UngDuong125/hw06-eshop-api --log-failed | Select-String 'R-01|AssertionError|assertions|requests' " -ForegroundColor Yellow
gh run view 47636936388 --repo UngDuong125/hw06-eshop-api --log-failed | Select-String 'R-01|AssertionError|assertions \S|requests \S|expected' | ForEach-Object { ($_.Line -replace '^.*?Z ', '') }
