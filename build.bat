@echo off
rem Builds PyWeather into a single PyWeather.exe with PyInstaller.
rem
rem   build.bat          Build dist\PyWeather.exe
rem   build.bat clean    Delete build\ and dist\
rem
rem The first run creates a .venv folder and installs the app's requirements
rem and PyInstaller into it. You need Python 3.10 or newer.
setlocal EnableExtensions
cd /d "%~dp0"

set "VENV_DIR=%~dp0.venv"
set "PYTHON=%VENV_DIR%\Scripts\python.exe"

if /i "%~1"=="clean" goto :clean
if not "%~1"=="" (
    echo Unknown option "%~1". Use: build.bat  or  build.bat clean
    exit /b 1
)

rem --- Virtual environment -----------------------------------------------------
if not exist "%PYTHON%" (
    echo Creating virtual environment in .venv
    where py >nul 2>nul && (py -3 -m venv "%VENV_DIR%") || (python -m venv "%VENV_DIR%")
    if not exist "%PYTHON%" (
        echo Could not create .venv. Install Python 3.10 or newer from https://www.python.org/downloads/
        goto :failed
    )
)

rem --- Requirements and PyInstaller -------------------------------------------
echo Installing requirements and PyInstaller into .venv
"%PYTHON%" -m pip install --quiet --upgrade pip || goto :failed
"%PYTHON%" -m pip install --quiet "flet[desktop]>=1.1.4,<2" "flet-charts>=1.1.4,<2" "requests>=2.31" "pyinstaller>=6.10" || goto :failed

rem --- Build -------------------------------------------------------------------
rem --onefile       one PyWeather.exe
rem --windowed      no console window next to the app
rem --add-data      the app loads icon.ico from next to main.py
rem --collect-all   Flet loads parts of itself dynamically, so bundle it whole
rem --exclude-module  parts of Flet the app never uses (they need extra packages)
rem --specpath build  keeps the generated .spec file out of the project folder
echo Building dist\PyWeather.exe
"%PYTHON%" -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name PyWeather ^
    --icon "%~dp0icon.ico" ^
    --add-data "%~dp0icon.ico;." ^
    --collect-all flet ^
    --collect-all flet_desktop ^
    --collect-all flet_charts ^
    --exclude-module flet.testing ^
    --exclude-module flet.pytest_plugin ^
    --exclude-module flet.security ^
    --exclude-module flet.fastapi ^
    --exclude-module pytest ^
    --specpath build ^
    main.py || goto :failed

echo.
echo Done: dist\PyWeather.exe
exit /b 0

:clean
for %%D in (build dist __pycache__) do (
    if exist "%%D" (
        echo Removing %%D\
        rmdir /s /q "%%D"
    )
)
exit /b 0

:failed
echo.
echo Build failed.
exit /b 1
