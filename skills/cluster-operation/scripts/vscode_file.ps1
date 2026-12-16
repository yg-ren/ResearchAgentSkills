param([long]$Target, [string]$RemotePath, [string]$SaveClipboard)
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class RedstarReadfile {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
}
'@
Add-Type -AssemblyName System.Windows.Forms
$h=[IntPtr]$Target
[void][RedstarReadfile]::SetForegroundWindow($h)
Start-Sleep -Milliseconds 250
if ([RedstarReadfile]::GetForegroundWindow() -ne $h) {throw "Wrong foreground window"}
if ($RemotePath) {
  [System.Windows.Forms.SendKeys]::SendWait("^p")
  Start-Sleep -Milliseconds 300
  [System.Windows.Forms.Clipboard]::SetText($RemotePath)
  [System.Windows.Forms.SendKeys]::SendWait("^v")
  Start-Sleep -Milliseconds 600
  [System.Windows.Forms.SendKeys]::SendWait("{ENTER}")
  Start-Sleep -Milliseconds 1200
}
if ($SaveClipboard) {
  [System.Windows.Forms.SendKeys]::SendWait("^a")
  [System.Windows.Forms.SendKeys]::SendWait("^c")
  Start-Sleep -Milliseconds 400
  $s=[System.Windows.Forms.Clipboard]::GetText()
  [System.IO.File]::WriteAllText($SaveClipboard,$s,(New-Object System.Text.UTF8Encoding($false)))
  Write-Output ("Copied characters: "+$s.Length)
}
