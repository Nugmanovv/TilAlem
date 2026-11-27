@echo off
setlocal
title TilAlem - Site server
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" run_site.py %*
    goto finish
)
if exist "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" (
    "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" run_site.py %*
    goto finish
)
where py >nul 2>nul
if not errorlevel 1 (
    py -3 run_site.py %*
    goto finish
)
python run_site.py %*
:finish
if errorlevel 1 (
    echo.
    echo The site could not start. Read the message above.
    pause
)
endlocal
