param([Parameter(Mandatory=$true)][string]$Stage, [Parameter(Mandatory=$true)][string]$Output)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public class BooPhanPreview {
  [StructLayout(LayoutKind.Sequential)] public struct RECT {public int Left,Top,Right,Bottom;}
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern IntPtr GetDlgItem(IntPtr h,int id);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint flags);
  [DllImport("user32.dll")] public static extern bool ShowWindowAsync(IntPtr h, int command);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  public delegate bool EnumProc(IntPtr h,IntPtr p);
  [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr h,EnumProc f,IntPtr p);
  [DllImport("user32.dll",CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h,StringBuilder s,int n);
  [DllImport("user32.dll",CharSet=CharSet.Unicode,SetLastError=true)] public static extern IntPtr SendMessageTimeout(IntPtr h,uint m,IntPtr count,StringBuilder s,uint flags,uint timeout,out IntPtr result);
}
'@
$Stage = (Resolve-Path $Stage).Path
New-Item -ItemType Directory -Force $Output | Out-Null
$Output = (Resolve-Path $Output).Path
# Isolate settings and reproduce an older automatically saved Vietnamese default.
$oldLocalAppData=$env:LOCALAPPDATA
$env:LOCALAPPDATA=Join-Path $Output 'PreviewProfile'
New-Item -ItemType Directory -Force (Join-Path $env:LOCALAPPDATA 'booPhan') | Out-Null
$legacyLanguage='Vietnamese (Ti'+[char]0x1ebf+'ng Vi'+[char]0x1ec7+'t)'
@('[booPhan]',"Language=$legacyLanguage") | Set-Content (Join-Path $env:LOCALAPPDATA 'booPhan/settings.ini') -Encoding Unicode
$app = Start-Process -FilePath (Join-Path $Stage 'booPhan.exe') -WorkingDirectory $Stage -WindowStyle Normal -PassThru
try {
  for ($attempt=0; $attempt -lt 30; $attempt++) {
    Start-Sleep -Milliseconds 500
    $app.Refresh()
    if ($app.HasExited) { throw 'UI exited before preview' }
    if ($app.MainWindowHandle -ne 0) { break }
  }
  $window = $app.MainWindowHandle
  if ($window -eq 0) { throw 'No installer UI window' }
  [void][BooPhanPreview]::ShowWindowAsync($window,9)
  Start-Sleep -Seconds 2
  if ([BooPhanPreview]::IsIconic($window)) { throw 'Installer preview remained minimized' }
  $texts = [System.Collections.Generic.List[string]]::new()
  $callback = [BooPhanPreview+EnumProc]{ param($handle,$parameter)
    $text = [System.Text.StringBuilder]::new(1024)
    $result=[IntPtr]::Zero
    [void][BooPhanPreview]::SendMessageTimeout($handle,13,[IntPtr]1024,$text,2,1000,[ref]$result)
    if ($text.Length) { $texts.Add($text.ToString()) }
    return $true
  }
  [void][BooPhanPreview]::EnumChildWindows($window,$callback,[IntPtr]::Zero)
  $caption = [System.Text.StringBuilder]::new(256)
  [void][BooPhanPreview]::GetWindowText($window,$caption,256)
  $expected = 'booPhan ver ' + (Get-Content (Join-Path $Stage 'ventoy/version') -Raw).Trim()
  if ($caption.ToString() -ne $expected) { throw "Wrong installer title: $caption; expected $expected" }
  if (-not ($texts -contains 'Device') -or -not ($texts -contains 'Install') -or -not ($texts -contains 'Update')) { throw 'English default/migration failed' }
  $texts | Set-Content (Join-Path $Output 'Windows-UI-text.txt')
  $rect = [BooPhanPreview+RECT]::new()
  if (-not [BooPhanPreview]::GetWindowRect($window,[ref]$rect)) { throw 'Window bounds unavailable' }
  if ($rect.Right-$rect.Left -lt 300 -or $rect.Bottom-$rect.Top -lt 250) { throw 'Preview must contain the restored installer window' }
  $logo=[BooPhanPreview+RECT]::new()
  if (-not [BooPhanPreview]::GetWindowRect([BooPhanPreview]::GetDlgItem($window,1057),[ref]$logo)) { throw 'Brand logo bounds unavailable' }
  if ($logo.Left -lt ($rect.Left+($rect.Right-$rect.Left)/2) -or $logo.Right -gt $rect.Right -or $logo.Bottom -gt $rect.Bottom) { throw 'Brand logo must fit on the right side' }
  $bitmap = [System.Drawing.Bitmap]::new($rect.Right-$rect.Left,$rect.Bottom-$rect.Top)
  $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
  $dc = $graphics.GetHdc()
  try { if (-not [BooPhanPreview]::PrintWindow($window,$dc,0)) { throw 'Window preview failed' } }
  finally { $graphics.ReleaseHdc($dc) }
  $bitmap.Save((Join-Path $Output 'Windows-UI.png'))
  $graphics.Dispose(); $bitmap.Dispose()
  if (-not ($texts -match '@phucduckhanh')) { throw 'Contact missing from compiled UI; inspect saved screenshot and text' }
  if (-not ($texts -match 'Based on Ventoy')) { throw 'Upstream attribution missing from compiled UI; inspect saved screenshot and text' }
} finally {
  $env:LOCALAPPDATA=$oldLocalAppData
  if (-not $app.HasExited) { [void]$app.CloseMainWindow(); if (-not $app.WaitForExit(5000)) { $app.Kill() } }
}
