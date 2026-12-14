# Unity без окна (batchmode) для проекта Game/. Перед запуском закройте редактор Unity.
#   powershell -File tools/unity.ps1 <команда>
#   setup       — настройки проекта и сцена стойки (Editor/ProjectSetup.cs)
#   test        — EditMode-тесты (Core и View)
#   build-win   — сборка Windows в Game/Builds/Windows
#   build-web   — веб-сборка в play/
#   screenshot  — кадр стойки 640×480 в Game/Builds/Screens/counter.png
param([Parameter(Mandatory = $true)][ValidateSet('setup', 'test', 'build-win', 'build-web', 'screenshot')][string]$Command)

$ErrorActionPreference = 'Stop'
$game = (Resolve-Path (Join-Path $PSScriptRoot '..\Game')).Path
$version = (Select-String -Path "$game\ProjectSettings\ProjectVersion.txt" -Pattern '^m_EditorVersion: (.+)$').Matches[0].Groups[1].Value
$unity = "C:\Program Files\Unity\Hub\Editor\$version\Editor\Unity.exe"
if (-not (Test-Path $unity)) { throw "Нет Unity ${version}: $unity" }
if (Test-Path "$game\Temp\UnityLockfile") {
    try { [IO.File]::Open("$game\Temp\UnityLockfile", 'Open', 'ReadWrite', 'None').Close() }
    catch { throw 'Проект открыт в редакторе Unity — закройте его.' }
}

$logs = "$game\Builds\Logs"
New-Item -ItemType Directory -Force $logs | Out-Null
$log = "$logs\$Command.log"
$uargs = @('-batchmode', '-projectPath', "`"$game`"", '-logFile', "`"$log`"")
switch ($Command) {
    'setup'      { $uargs += @('-nographics', '-quit', '-executeMethod', 'BankOrBali.EditorTools.ProjectSetup.Apply') }
    'test'       { $uargs += @('-nographics', '-runTests', '-testPlatform', 'EditMode', '-testResults', "`"$logs\test-results.xml`"") }
    'build-win'  { $uargs += @('-nographics', '-quit', '-buildTarget', 'Win64', '-executeMethod', 'BankOrBali.EditorTools.Builds.BuildWindows') }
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
"Unity: код выхода $($p.ExitCode), лог $log"
exit $p.ExitCode
