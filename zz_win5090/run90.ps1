# run90.ps1: the ProRes files of D:\AITEMP\bae-prores in After Effects, then in Premiere, both on a desktop nobody sees. Prints numbers only.
$r='D:\AITEMP\bae-prores'; $who='D:\AITEMP\bae-adobe\who.txt'; $turn='D:\AITEMP\bae-adobe\turn.txt'; $me='ProRes 核对（AE、Premiere，看不见的桌面）'
$utf=New-Object Text.UTF8Encoding $false
function Mem { [int]((Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory/1MB) }
function Turn { ([IO.File]::ReadAllText($turn,[Text.Encoding]::UTF8)).Trim([char]0xFEFF,"`r","`n",' ') }
function Note($t){ [IO.File]::AppendAllText($who,"$(Get-Date -Format 'MM-dd HH:mm:ss') ${me}：$t`r`n",$utf) }
Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices; using System.Text;
public static class Hid2 {
 [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)] struct SI { public int cb; public string r1; public string desktop; public string title; public int x,y,w,h,cx,cy,fill,flags; public short show, r2; public IntPtr r3, i, o, e; }
 [StructLayout(LayoutKind.Sequential)] struct PI { public IntPtr p, t; public int pid, tid; }
 [DllImport("user32.dll", CharSet=CharSet.Unicode, SetLastError=true)] static extern IntPtr CreateDesktopW(string n, IntPtr a, IntPtr b, int f, uint access, IntPtr s);
 [DllImport("kernel32.dll", CharSet=CharSet.Unicode, SetLastError=true)] static extern bool CreateProcessW(string app, StringBuilder cmd, IntPtr a, IntPtr b, bool inherit, uint flags, IntPtr env, string dir, ref SI si, out PI pi);
 public static int Start(string desktop, string cmd, string dir) {
  if (CreateDesktopW(desktop, IntPtr.Zero, IntPtr.Zero, 0, 0x10000000, IntPtr.Zero) == IntPtr.Zero) return -1;
  SI si = new SI(); si.cb = Marshal.SizeOf(typeof(SI)); si.desktop = desktop; PI pi;
  return CreateProcessW(null, new StringBuilder(cmd), IntPtr.Zero, IntPtr.Zero, false, 0x08000000, IntPtr.Zero, dir, ref si, out pi) ? pi.pid : -2; } }
'@
$t=Turn; $m=Mem; $busy=@(Get-Process AfterFX,'Adobe Premiere Pro',aerender -ErrorAction SilentlyContinue)
"turn: $t | commit free $m GB | AE or Premiere open: $(($busy | %{ "$($_.ProcessName) $($_.Id)" }) -join ', ')"
if($t -notmatch '空着。?$'){ 'NOT NOW: somebody has the turn'; exit }
if($m -lt 33){ 'NOT NOW: memory'; exit }
if($busy.Count){ 'NOT NOW: one is open that is not ours'; exit }
if(-not (Test-Path "$r\movies\prores422.mov")){ 'NOT NOW: no files'; exit }
[IO.File]::WriteAllText($turn,"$me`r`n",(New-Object Text.UTF8Encoding $true)); Note '开始，约 10 分钟，不占鼠标键盘'
function Watch($id,$done,$seconds){ $e=(Get-Date).AddSeconds($seconds); while((Get-Date) -lt $e){ if(& $done){ return 'done' }; $p=Get-Process -Id $id -ErrorAction SilentlyContinue; if(-not $p){ return 'it ended' }; if((Mem) -lt 30){ return 'MEMORY' }; Start-Sleep 2 }; 'TIME' }
try {
 Remove-Item "$r\movies\*.ae.png","$r\movies\ae.txt" -ErrorAction SilentlyContinue; Copy-Item -Recurse -Force "$r\win5090\check" "$r\"; Remove-Item -Recurse -Force "$r\check\results" -ErrorAction SilentlyContinue
 $jsx="$r\ae_run.jsx"; [IO.File]::WriteAllText($jsx,"`$.global.AE_DIR = 'D:/AITEMP/bae-prores/movies'; `$.global.AE_QUIT = true;`r`n"+[IO.File]::ReadAllText("$r\win5090\ae_read.jsx"),$utf)
 $ae=(Get-ChildItem 'C:\Program Files\Adobe\Adobe After Effects 2026' -Recurse -Depth 2 -Filter AfterFX.exe | select -First 1).FullName
 $s=Get-Date; $id=[Hid2]::Start('bae-prores-ae',"`"$ae`" -r `"$jsx`"",$r); Note "AE 开了 (pid $id)"
 $w=Watch $id { Test-Path "$r\movies\ae.txt" } 240; "AE $((Get-Item $ae).VersionInfo.ProductVersion): $w after $([int]((Get-Date)-$s).TotalSeconds) s"; Get-Content "$r\movies\ae.txt" -Encoding UTF8 -ErrorAction SilentlyContinue
 $p=Get-Process -Id $id -ErrorAction SilentlyContinue; if($p -and -not $p.WaitForExit(60000)){ "AE $id has not quit"; Note "AE $id 没有自己退出"; if((Mem) -lt 30){ Stop-Process -Id $id -Force; 'ended by force: memory' } } else { Note 'AE 已正常关掉' }
 $env:PYTHONUTF8='1'; python "$r\win5090\compare.py" "$r\movies" "$r\movies" '.ae.png'
 if(@(Get-Process AfterFX -ErrorAction SilentlyContinue).Count -eq 0 -and (Mem) -ge 33){
  $s=Get-Date; $id=[Hid2]::Start('bae-prores-pr',"powershell -NoProfile -ExecutionPolicy Bypass -File `"$r\check\run.ps1`" -NoAfterEffects -Restarts 1",$r); Note "Premiere 开始 ($id)"
  $w=Watch $id { Test-Path "$r\check\results\RESULT.txt" } 720; "Premiere: $w after $([int]((Get-Date)-$s).TotalSeconds) s"; if($w -eq 'MEMORY'){ Get-Process 'Adobe Premiere Pro' -ErrorAction SilentlyContinue | %{ [void]$_.CloseMainWindow(); Start-Sleep 8; if(-not $_.HasExited){ $_.Kill() } } }
  Get-Content "$r\check\results\RESULT.txt" -Encoding UTF8 -ErrorAction SilentlyContinue | select -First 40; Get-Content "$r\check\results\log.txt" -Encoding UTF8 -ErrorAction SilentlyContinue | select -Last 12
  Get-ChildItem "$r\check\results\steps" -Filter *.json -ErrorAction SilentlyContinue | %{ $j=[IO.File]::ReadAllText($_.FullName) | ConvertFrom-Json; $q=$j.result; "$($_.BaseName): $(if($j.error){'ERROR '+$j.error}else{"$($q.size -join 'x') length $($q.length) video $($q.video) audio $($q.audio) offline $($q.offline) alpha $($q.interpretation.alpha) set $($q.interpretation.now) picture $($q.shot)"})" }
  python "$r\win5090\compare.py" "$r\movies" "$r\check\results\frames" '.png'
 } else { "Premiere not started: AE is there or memory $(Mem) GB" }
} finally { [IO.File]::WriteAllText($turn,"用完，空着`r`n",(New-Object Text.UTF8Encoding $true)); Note '用完，空着'; "commit free $(Mem) GB; left open by us: $(@(Get-Process AfterFX,'Adobe Premiere Pro' -ErrorAction SilentlyContinue).Count)" }
