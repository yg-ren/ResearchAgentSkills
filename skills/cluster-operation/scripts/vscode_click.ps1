param([long]$Target, [double]$X, [double]$Y, [string]$Keys = "")
if ($X -lt 0 -or $X -gt 1 -or $Y -lt 0 -or $Y -gt 1) { throw "Click coordinates must lie within the window (0 to 1)." }
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class RedstarClick {
  [StructLayout(LayoutKind.Sequential)] public struct Rect { public int L,T,R,B; }
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out Rect r);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint x, uint y, uint d, UIntPtr p);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
'@
Add-Type -AssemblyName System.Windows.Forms
[void][RedstarClick]::SetProcessDPIAware()
$h = [IntPtr]$Target
[void][RedstarClick]::SetForegroundWindow($h)
Start-Sleep -Milliseconds 250
if ([RedstarClick]::GetForegroundWindow() -ne $h) { throw "Wrong foreground window; input stopped." }
$r=New-Object RedstarClick+Rect
[void][RedstarClick]::GetWindowRect($h,[ref]$r)
[void][RedstarClick]::SetCursorPos([int]($r.L+($r.R-$r.L)*$X),[int]($r.T+($r.B-$r.T)*$Y))
[RedstarClick]::mouse_event(2,0,0,0,[UIntPtr]::Zero)
[RedstarClick]::mouse_event(4,0,0,0,[UIntPtr]::Zero)
Start-Sleep -Milliseconds 300
if ($Keys) { [System.Windows.Forms.SendKeys]::SendWait($Keys) }
