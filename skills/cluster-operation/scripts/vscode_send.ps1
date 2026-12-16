param([long]$Target, [string]$CommandFile, [switch]$Execute)
# Caller must visually verify the remote terminal pane and idle prompt first.
if (-not $CommandFile) { throw "CommandFile is required." }
$command = [System.IO.File]::ReadAllText($CommandFile).TrimEnd([char[]]"`r`n")
if (-not $command) { throw "Empty command." }
if ($command.Contains("`n") -or $command.Contains("`r")) { throw "Only one physical shell command line is accepted." }
if ($command.Length -gt 3500) { throw "Command exceeds the tested 3500-character paste limit; split the transfer." }
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class ClusterTerminal {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
}
'@
Add-Type -AssemblyName System.Windows.Forms
$h = [IntPtr]$Target
[void][ClusterTerminal]::SetForegroundWindow($h)
Start-Sleep -Milliseconds 350
if ([ClusterTerminal]::GetForegroundWindow() -ne $h) { throw "Wrong foreground window; no input sent." }
[System.Windows.Forms.Clipboard]::SetText($command)
[System.Windows.Forms.SendKeys]::SendWait("^v")
Start-Sleep -Milliseconds 500
if ($Execute) {
  if ([ClusterTerminal]::GetForegroundWindow() -ne $h) { throw "Focus changed; command pasted but not executed." }
  [System.Windows.Forms.SendKeys]::SendWait("{ENTER}")
}
