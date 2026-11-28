@echo off
REM CyberLabs - one-click start (Windows)
cd /d "%~dp0"
if not exist .labOff (python -m venv .venv)
call .venv\Scripts\activate.bat
pip install -q -r requirements.txt
python manage.py migrate --noinput
python manage.py seed_labs
echo.
echo   CyberLabs is running:  http://127.0.0.1:8000/
echo.
start "" http://127.0.0.1:8000/
python manage.py runserver 0.0.0.0:8000
pause
