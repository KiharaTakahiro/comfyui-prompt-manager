@echo off
cd /d %~dp0

rem Check if Poetry is installed
where poetry >nul 2>&1
if %ERRORLEVEL%==0 (
    echo Poetry detected. Installing with Poetry...
    poetry install
    if ERRORLEVEL 1 goto error
    goto end
)

echo Poetry not found. Using local virtual environment in .venv
where python >nul 2>&1
if %ERRORLEVEL%==0 (
    set "PYEXEC=python"
) else (
    where py >nul 2>&1
    if %ERRORLEVEL%==0 (
        set "PYEXEC=py -3"
    ) else (
        goto no_python
    )
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    "%PYEXEC%" -m venv .venv
    if ERRORLEVEL 1 goto error
)
echo Upgrading pip...
.venv\Scripts\python.exe -m pip install --upgrade pip
if ERRORLEVEL 1 goto error
echo Installing package and dependencies...
.venv\Scripts\python.exe -m pip install -e .
if ERRORLEVEL 1 goto error
goto end

:no_python
echo ERROR: Python interpreter not found on PATH.
echo Install Python 3.13+ and run this script again.
goto error

:error
echo.
echo Installation failed.
pause
exit /b 1

:end
echo.
echo Installation complete.
pause
exit /b 0
