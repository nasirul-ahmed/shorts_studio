@echo off
rem Sends every waiting video to Telegram and checks for your taps every 30 seconds. Closing this window goes back to every 5 minutes.
cd /d "%~dp0"
if not exist venv\Scripts\python.exe (echo Run setup.bat first. & pause & exit /b 1)
venv\Scripts\python studio.py phone
pause
