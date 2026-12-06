# Builds and runs the HID parser checks on the PC (VS Build Tools, x64). Output goes to build\hosttest.
$root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
New-Item -ItemType Directory -Force (Join-Path $root "build\hosttest") | Out-Null
$vcvars = & "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -all -products * -find "VC\Auxiliary\Build\vcvars64.bat" | Select-Object -First 1
if (-not $vcvars) { Write-Error "vcvars64.bat not found (install VS Build Tools with C++)"; exit 1 }
# Relative paths only: the bat is ASCII and the project path has accents. vcvars chokes on some PATH entries.
@"
@set "PATH=%SystemRoot%\system32;%SystemRoot%;%SystemRoot%\System32\Wbem;%ProgramFiles(x86)%\Microsoft Visual Studio\Installer"
@call "$vcvars" >nul
cl /nologo /W3 /TP /wd4996 /wd4244 /wd4267 /DNDEBUG /Itools\hosttest /Isrc /Ithird_party\btstack\src tools\hosttest\test_hid_parse.c src\bt360_hid_parse.c third_party\btstack\src\btstack_hid_parser.c third_party\btstack\src\btstack_util.c /Fobuild\hosttest\ /Febuild\hosttest\test_hid_parse.exe
"@ | Set-Content -Encoding ascii (Join-Path $root "build\hosttest\build.bat")
Push-Location $root
try {
    $log = cmd /c "build\hosttest\build.bat"
    if ($LASTEXITCODE -ne 0) { $log; exit 1 }
    & ".\build\hosttest\test_hid_parse.exe"
    exit $LASTEXITCODE
} finally { Pop-Location }
