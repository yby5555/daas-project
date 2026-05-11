@echo off
setlocal

REM Always switch to the project root, even if this script is started from docs/
cd /d "%~dp0.."

echo Starting service from:
echo %CD%
echo.

python run.py %*
endlocal
