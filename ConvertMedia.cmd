@echo off
setlocal DisableDelayedExpansion
set "SOURCE_DISC=%~f1"
if not defined SOURCE_DISC if exist "%~dp0tq.daphne\tq.m2v" set "SOURCE_DISC=%~dp0tq.daphne"
if not defined SOURCE_DISC if exist "%~dp0Thayer's Quest.zip" set "SOURCE_DISC=%~dp0Thayer's Quest.zip"
if not defined SOURCE_DISC set "SOURCE_DISC=%~dp0Thayer's Quest_2.zip.001"
if not exist "%SOURCE_DISC%" (
    echo Drag the .zip.001, inner ZIP or tq.daphne folder onto ConvertMedia.cmd.
    goto fail
)
if not exist "%~dp0ThayersQuest.sfc" (
    echo Download ThayersQuest.sfc and place it beside this launcher.
    goto fail
)
pushd "%~dp0" || goto fail
where py.exe >nul 2>nul
if not errorlevel 1 (
    py -3 tools\build_game.py "%SOURCE_DISC%" --rom ThayersQuest.sfc
) else (
    python tools\build_game.py "%SOURCE_DISC%" --rom ThayersQuest.sfc
)
if errorlevel 1 (
    popd
    goto fail
)
popd
echo Copy the distribution folder to your SD card.
pause
exit /b 0
:fail
echo Conversion failed. See CONVERTER.md for setup.
pause
exit /b 1
