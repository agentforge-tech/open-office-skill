@echo off
rem open-office-skill one-click bootstrap for Windows (cmd / double-click friendly).
rem Equivalent to: powershell -NoProfile -ExecutionPolicy Bypass -File auto\bootstrap.ps1
rem NOTE: keep this file ASCII-only; cmd reads .cmd with the OEM code page, so UTF-8
rem Chinese text here would be garbled on non-UTF-8 consoles.
setlocal
chcp 65001 >nul 2>nul
set "SCRIPT_DIR=%~dp0"
set "PS_SCRIPT=%SCRIPT_DIR%bootstrap.ps1"

where powershell >nul 2>nul
if errorlevel 1 (
  echo [ERROR] PowerShell not found. Requires Windows 10 or later.
  exit /b 1
)

if not exist "%PS_SCRIPT%" (
  echo [ERROR] missing script: %PS_SCRIPT%
  exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -File "%PS_SCRIPT%" %*
exit /b %ERRORLEVEL%
