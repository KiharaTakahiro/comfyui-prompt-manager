@echo off
cd /d %~dp0

rem Prefer Poetry when available
where poetry >nul 2>&1
if %ERRORLEVEL%==0 (
    echo Poetry detected. Starting with Poetry...
    poetry run uvicorn src.app:app --reload --host 127.0.0.1 --port 8080
    goto end
)

echo Poetry not found. Using local virtual environment if available.
if exist ".venv\Scripts\uvicorn.exe" (
    .venv\Scripts\uvicorn.exe src.app:app --reload --host 127.0.0.1 --port 8080
    goto end
)

echo ERROR: No Poetry installation and no local .venv found.
echo Run install.bat first to set up the environment.
pause
exit /b 1

:end
