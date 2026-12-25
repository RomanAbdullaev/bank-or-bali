# Unity без окна (batchmode) для проекта Game/. Перед запуском закройте редактор Unity.
#   powershell -File tools/unity.ps1 <команда>
#   setup       — настройки проекта и сцена стойки (Editor/ProjectSetup.cs)
#   test        — EditMode-тесты (Core и View)
#   build-win   — сборка Windows в Game/Builds/Windows
#   build-web   — веб-сборка в play/
#   build-trial — сборка для тестировщиков (только учебная неделя) в Game/Builds/Trial + zip в Game/Builds
#   screenshot  — кадр стойки 640×480 в Game/Builds/Screens/counter.png
#   selfcheck   — в собранной игре (build-win) бот проходит всю кампанию: скриншоты и проверка кликов
#                 в Game/Builds/Screens/auto (окно 1280×720, ×2) и auto-wide (1500×1000, с рамкой)
param([Parameter(Mandatory = $true)][ValidateSet('setup', 'test', 'build-win', 'build-web', 'build-trial', 'screenshot', 'selfcheck')][string]$Command)

$ErrorActionPreference = 'Stop'
$game = (Resolve-Path (Join-Path $PSScriptRoot '..\Game')).Path
$version = (Select-String -Path "$game\ProjectSettings\ProjectVersion.txt" -Pattern '^m_EditorVersion: (.+)$').Matches[0].Groups[1].Value
$unity = "C:\Program Files\Unity\Hub\Editor\$version\Editor\Unity.exe"
if (-not (Test-Path $unity)) { throw "Нет Unity ${version}: $unity" }
if (Test-Path "$game\Temp\UnityLockfile") {
    try { [IO.File]::Open("$game\Temp\UnityLockfile", 'Open', 'ReadWrite', 'None').Close() }
    catch { throw 'Проект открыт в редакторе Unity — закройте его.' }
}

if ($Command -eq 'selfcheck') {
    $exe = "$game\Builds\Windows\BankOrBali.exe"
    if (-not (Test-Path $exe)) { throw 'Нет сборки — сначала build-win.' }
    $fail = 0
    foreach ($run in @(@('auto', 1280, 720), @('auto-wide', 1500, 1000))) {
        $dir = "$game\Builds\Screens\$($run[0])"
        if (Test-Path $dir) { Remove-Item -Recurse -Force $dir }
        $p = Start-Process -FilePath $exe -ArgumentList @('-screen-width', $run[1], '-screen-height', $run[2], '-screen-fullscreen', '0', '-bob-shots', "`"$dir`"") -PassThru
        if (-not $p.WaitForExit(600000)) { $p.Kill(); throw "Игра не закрылась за 10 минут ($($run[0]))" }
        $shots = @(Get-ChildItem $dir -Filter *.png).Count
        $ray = Get-Content "$dir\raycast.txt"
        $bad = @($ray | Where-Object { $_ -like 'FAIL*' })
        "$($run[0]) $($run[1])×$($run[2]): скриншотов $shots, клики: $($ray.Count - $bad.Count) из $($ray.Count)"
        $bad
        if ($shots -lt 11 -or $bad.Count) { $fail = 1 }
    }
    exit $fail
}

$logs = "$game\Builds\Logs"
New-Item -ItemType Directory -Force $logs | Out-Null
$log = "$logs\$Command.log"
$uargs = @('-batchmode', '-projectPath', "`"$game`"", '-logFile', "`"$log`"")
if ($Command -eq 'test') { Remove-Item "$logs\test-results.xml" -ErrorAction SilentlyContinue } # иначе при ошибке компиляции покажем прошлый прогон
switch ($Command) {
    'setup'      { $uargs += @('-nographics', '-quit', '-executeMethod', 'BankOrBali.EditorTools.ProjectSetup.Apply') }
    'test'       { $uargs += @('-nographics', '-runTests', '-testPlatform', 'EditMode', '-testResults', "`"$logs\test-results.xml`"") }
    'build-win'  { $uargs += @('-nographics', '-quit', '-buildTarget', 'Win64', '-executeMethod', 'BankOrBali.EditorTools.Builds.BuildWindows') }
    'build-trial' { $uargs += @('-nographics', '-quit', '-buildTarget', 'Win64', '-executeMethod', 'BankOrBali.EditorTools.Builds.BuildTrial') }
    'build-web'  { $uargs += @('-nographics', '-quit', '-buildTarget', 'WebGL', '-executeMethod', 'BankOrBali.EditorTools.Builds.BuildWeb') }
    'screenshot' { $uargs += @('-quit', '-executeMethod', 'BankOrBali.EditorTools.Builds.Screenshot') }
}

$p = Start-Process -FilePath $unity -ArgumentList $uargs -Wait -PassThru -NoNewWindow
Select-String -Path $log -Pattern '\[BankOrBali\]|error CS\d+|Build Finished|Test run completed|Exception:' |
    Select-Object -Last 20 | ForEach-Object { $_.Line }
if ($Command -eq 'test' -and (Test-Path "$logs\test-results.xml")) {
    $run = ([xml](Get-Content "$logs\test-results.xml" -Raw)).'test-run'
    "Тесты: всего $($run.total), прошло $($run.passed), упало $($run.failed)"
}
if ($Command -eq 'build-trial' -and $p.ExitCode -eq 0) {
    $ver = ([regex]::Match((Get-Content "$game\Assets\Scripts\Core\GameVersion.cs" -Raw), 'Value = "([^"]+)"')).Groups[1].Value
    $zip = "$game\Builds\BankOrBali-test-$ver.zip"
    if (Test-Path $zip) { Remove-Item -Force $zip }
    Get-ChildItem "$game\Builds\Trial" | Where-Object { $_.Name -notlike '*DoNotShip*' -and $_.Name -notlike '*DontShip*' } |
        Compress-Archive -DestinationPath $zip
    "Архив для тестировщиков: $zip ($([math]::Round((Get-Item $zip).Length / 1MB)) МБ)"
}
"Unity: код выхода $($p.ExitCode), лог $log"
exit $p.ExitCode
