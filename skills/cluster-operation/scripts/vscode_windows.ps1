Add-Type @'
using System;
using System.Text;
using System.Runtime.InteropServices;
public class RedstarWindows {
  public delegate bool Callback(IntPtr h, IntPtr p);
  [DllImport("user32.dll")] public static extern bool EnumWindows(Callback cb, IntPtr p);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder b, int n);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
}
'@
$script:found = @()
[RedstarWindows]::EnumWindows({param($h, $p)
  if ([RedstarWindows]::IsWindowVisible($h)) {
    $b = New-Object System.Text.StringBuilder 2048
    [void][RedstarWindows]::GetWindowText($h, $b, 2048)
    if ($b.ToString() -like "*Visual Studio Code*") {
      [uint32]$procId = 0
      [void][RedstarWindows]::GetWindowThreadProcessId($h, [ref]$procId)
      $script:found += [pscustomobject]@{Handle=$h.ToInt64(); Process=$procId; Title=$b.ToString()}
    }
  }
  return $true
}, [IntPtr]::Zero) | Out-Null
$script:found | ConvertTo-Json -Compress
