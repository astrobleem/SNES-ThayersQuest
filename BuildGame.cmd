@echo off
setlocal DisableDelayedExpansion
set "SOURCE_DISC=%~f1"
if not defined SOURCE_DISC if exist "%~dp0tq.daphne\tq.m2v" set "SOURCE_DISC=%~dp0tq.daphne"
if not defined SOURCE_DISC if exist "%~dp0Thayer's Quest.zip" set "SOURCE_DISC=%~dp0Thayer's Quest.zip"
if not defined SOURCE_DISC set "SOURCE_DISC=%~dp0Thayer's Quest_2.zip.001"
if not exist "%SOURCE_DISC%" (
    echo Drag the .zip.001, the inner .zip or the tq.daphne folder onto BuildGame.cmd.
    goto fail
)
where wsl.exe >nul 2>nul || goto missing
set "WSLENV=SOURCE_DISC/p:%WSLENV%"
wsl.exe --cd "%~dp0." --exec bash tools/build_wsl.sh
if errorlevel 1 goto fail
echo Copy the distribution folder to your SD card.
pause
exit /b 0
:missing
echo Install WSL with a Linux distribution first.
:fail
echo Build failed. See BUILD.md for setup.
pause
exit /b 1
