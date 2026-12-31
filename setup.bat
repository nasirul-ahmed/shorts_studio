@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul || (echo Install Python 3.12 from python.org first. & pause & exit /b 1)
where node >nul 2>nul || (echo Install Node 22 LTS from nodejs.org first. & pause & exit /b 1)
if not exist venv (py -3.12 -m venv venv 2>nul || py -3 -m venv venv || goto fail)
echo Installing Python packages...
venv\Scripts\python -m pip install --quiet --disable-pip-version-check -r requirements.txt || goto fail
echo Installing the renderer...
pushd studios\cardboard\engine
call npm install --no-audit --no-fund || (popd & goto fail)
popd
if not exist models mkdir models
set "OLD=%~dp0..\cardboard_shorts_automation"
if exist "%OLD%\models" (for %%F in (kokoro-v1.0.int8.onnx voices-v1.0.bin GeneralUser-GS.sf2) do if not exist "models\%%F" if exist "%OLD%\models\%%F" copy "%OLD%\models\%%F" models\ >nul)
set KOKORO=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
if not exist models\kokoro-v1.0.int8.onnx (echo Downloading voices, 120 MB... & curl -fL -o models\k.tmp %KOKORO%/kokoro-v1.0.int8.onnx && move /y models\k.tmp models\kokoro-v1.0.int8.onnx >nul || goto fail)
if not exist models\voices-v1.0.bin (curl -fL -o models\v.tmp %KOKORO%/voices-v1.0.bin && move /y models\v.tmp models\voices-v1.0.bin >nul || goto fail)
if not exist models\GeneralUser-GS.sf2 (echo Downloading instruments, 32 MB... & curl -fL -o models\g.tmp https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/main/GeneralUser-GS.sf2 && move /y models\g.tmp models\GeneralUser-GS.sf2 >nul || goto fail)
venv\Scripts\python core\migrate.py || goto fail
echo.
venv\Scripts\python studio.py doctor
echo.
echo Next: follow README.md, part 2
pause
exit /b 0
:fail
echo Setup stopped. Send the message above to Claude.
pause
exit /b 1
