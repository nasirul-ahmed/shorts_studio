@echo off
rem Lets you use Claude Code from your phone while this window is open. Restarts itself if the internet drops for long. Close the window to stop.
cd /d "%~dp0"
:again
call claude remote-control --name "Shorts Studio"
echo.
echo It stopped. Starting again in 30 seconds. Close this window to stop it for good.
timeout /t 30
goto again
