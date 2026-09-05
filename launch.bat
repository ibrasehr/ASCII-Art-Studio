@echo off
setlocal

:: Windows Silent Launcher for ASCII Art Studio
:: Uses pythonw to launch without a persistent console window.

set "SCRIPT_PATH=%~dp0ascii_art_studio.py"

:: 1. Check Spyder runtime environment
if exist "%LOCALAPPDATA%\spyder-6\envs\spyder-runtime\pythonw.exe" (
    start "" "%LOCALAPPDATA%\spyder-6\envs\spyder-runtime\pythonw.exe" "%SCRIPT_PATH%"
    exit /b 0
)

:: 2. Check standard pythonw in PATH
where pythonw >nul 2>nul
if %errorlevel% equ 0 (
    start "" pythonw "%SCRIPT_PATH%"
    exit /b 0
)

:: 3. Check Python launcher pyw
where pyw >nul 2>nul
if %errorlevel% equ 0 (
    start "" pyw "%SCRIPT_PATH%"
    exit /b 0
)

:: 4. Fallback to python / py if pythonw is missing
where python >nul 2>nul
if %errorlevel% equ 0 (
    start "" python "%SCRIPT_PATH%"
    exit /b 0
)

where py >nul 2>nul
if %errorlevel% equ 0 (
    start "" py "%SCRIPT_PATH%"
    exit /b 0
)

echo [ERROR] Python environment not found. Please install Python and required packages.
pause
exit /b 1
