param(
  [Parameter(Mandatory)] [string]$Inner,   # .ps1 file to run inside a real console window
  [Parameter(Mandatory)] [string]$Out,     # PNG output path
  [int]$Cols = 150, [int]$Rows = 55, [int]$TimeoutSec = 300
)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W {
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
}
"@
[W]::SetProcessDPIAware() | Out-Null
$title = 'Windows PowerShell - HW06 23120034 #' + (Get-Random -Maximum 99999)
$marker = [IO.Path]::Combine($env:TEMP, "capdone_" + [guid]::NewGuid().ToString("N"))
$wrapper = [IO.Path]::Combine($env:TEMP, "capwrap_" + [guid]::NewGuid().ToString("N") + ".ps1")
@"
`$Host.UI.RawUI.WindowTitle = '$title'
try { `$Host.UI.RawUI.BufferSize = New-Object Management.Automation.Host.Size($Cols, 3000) } catch {}
`$mx = `$Host.UI.RawUI.MaxPhysicalWindowSize
try { `$Host.UI.RawUI.WindowSize = New-Object Management.Automation.Host.Size([Math]::Min($Cols, `$mx.Width), [Math]::Min($Rows, `$mx.Height)) } catch { Write-Host `$_ }
Set-Location 'D:\KiemThuPM\hw06-eshop-api'
. '$Inner'
New-Item -ItemType File '$marker' | Out-Null
Start-Sleep 600
"@ | Set-Content -Encoding utf8 $wrapper
$p = Start-Process conhost.exe -ArgumentList "powershell.exe -NoProfile -NoLogo -ExecutionPolicy Bypass -File `"$wrapper`"" -PassThru
$t = 0
while (-not (Test-Path $marker) -and $t -lt $TimeoutSec) { Start-Sleep -Milliseconds 500; $t += 0.5 }
Start-Sleep -Milliseconds 1200
$h = [IntPtr]::Zero
foreach ($i in 1..20) { $w = Get-Process | Where-Object { $_.MainWindowTitle -eq $title } | Select-Object -First 1; if ($w) { $h = $w.MainWindowHandle; $owner = $w.Id; break }; Start-Sleep -Milliseconds 300 }
if ($h -eq [IntPtr]::Zero) { throw "no window handle" }
[W]::ShowWindow($h, 9) | Out-Null; [W]::SetForegroundWindow($h) | Out-Null; Start-Sleep -Milliseconds 600
$r = New-Object W+RECT; [W]::GetWindowRect($h, [ref]$r) | Out-Null
$bmp = New-Object Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
$g = [Drawing.Graphics]::FromImage($bmp); $hdc = $g.GetHdc()
[W]::PrintWindow($h, $hdc, 2) | Out-Null
$g.ReleaseHdc($hdc); $g.Dispose()
$bmp.Save($Out, [Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
Stop-Process -Id $owner -Force -ErrorAction SilentlyContinue; Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -like "*$wrapper*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Remove-Item $marker, $wrapper -ErrorAction SilentlyContinue
"saved $Out ($($r.R - $r.L)x$($r.B - $r.T))"
