@echo off
cd /d "%~dp0"
echo ============================================================
echo   Transaction Problem Detection and Alert System
echo   5th-Semester Academic Mini Project Prototype
echo ============================================================
echo * Application URL: http://127.0.0.1:5000
echo * User Portal:     http://127.0.0.1:5000/login
echo * Officer Portal:  http://127.0.0.1:5000/officer/login
echo ============================================================
echo.

if exist ".\venv\Scripts\python.exe" (
    echo [INFO] Starting with venv python...
    ".\venv\Scripts\python.exe" run.py
    if %ERRORLEVEL% equ 0 goto end
)

if exist "C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.13_3.13.3824.0_x64__qbz5n2kfra8p0\python3.13.exe" (
    echo [INFO] Starting with Windows Python 3.13...
    "C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.13_3.13.3824.0_x64__qbz5n2kfra8p0\python3.13.exe" run.py
    if %ERRORLEVEL% equ 0 goto end
)

echo [INFO] Starting with system default python...
python run.py

:end
pause
