@echo off
setlocal
cd /d "%~dp0"

net session >nul 2>&1
if %errorlevel% neq 0 (
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process cmd -ArgumentList '/c ""%~dpnx0""' -Verb RunAs"
    exit /b
)

if not exist "backend\venv" (
    echo [ERROR] No se detecto el entorno virtual en backend\venv.
    echo Por favor, ejecuta primero 'instalar.bat'.
    pause
    exit /b 1
)

if exist "backend\venv\Scripts\pythonw.exe" (
    start "" "backend\venv\Scripts\pythonw.exe" run_desktop_webview.py
    exit /b 0
)

if exist "backend\venv\Scripts\python.exe" (
    start "" "backend\venv\Scripts\python.exe" run_desktop_webview.py
    exit /b 0
)

echo [ERROR] No se encontro Python en backend\venv\Scripts\
pause
exit /b 1
