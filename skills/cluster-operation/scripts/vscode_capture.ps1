param([long]$Target, [string]$OutputPath)
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class RedstarCapture {
  [StructLayout(LayoutKind.Sequential)] public struct Rect {public int L,T,R,B;}
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out Rect r);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
'@
Add-Type -AssemblyName System.Drawing
[void][RedstarCapture]::SetProcessDPIAware()
$h = [IntPtr]$Target
if ([RedstarCapture]::IsIconic($h)) { [void][RedstarCapture]::ShowWindow($h, 9) }
[void][RedstarCapture]::SetForegroundWindow($h)
Start-Sleep -Milliseconds 700
if ([RedstarCapture]::GetForegroundWindow() -ne $h) { throw "Requested VS Code window did not become foreground; capture stopped." }
$r = New-Object RedstarCapture+Rect
[void][RedstarCapture]::GetWindowRect($h, [ref]$r)
$b = New-Object System.Drawing.Bitmap ($r.R-$r.L), ($r.B-$r.T)
$g = [System.Drawing.Graphics]::FromImage($b)
try { $g.CopyFromScreen($r.L, $r.T, 0, 0, $b.Size); $b.Save($OutputPath, [System.Drawing.Imaging.ImageFormat]::Png) }
finally { $g.Dispose(); $b.Dispose() }
Write-Output $OutputPath
