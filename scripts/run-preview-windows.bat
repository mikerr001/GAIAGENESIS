@echo off
setlocal
cd /d "%~dp0.."
where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher not found. Install Python 3.12 or 3.13 first.
  pause
  exit /b 1
)
py -3.12 --version >nul 2>nul
if errorlevel 1 (
  echo Python 3.12 was not found. GAIAGENESIS requires Python >=3.12 and ^<3.14.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" py -3.12 -m venv .venv
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
python -m pip install -e .
if errorlevel 1 (
  echo Installation failed. Review the error above.
  pause
  exit /b 1
)
echo.
echo Starting GAIAGENESIS. Open http://127.0.0.1:8765
gaiagenesis serve
pause
