@echo off
cd /d "%~dp0"
if exist "%~dp0ai-fit\instance\ngrok.yml" (
  "%~dp0ai-fit\.gpu-runtime\Scripts\python.exe" -u "%~dp0ai-fit\scripts\run_live.py"
) else (
  "%~dp0ai-fit\.gpu-runtime\Scripts\python.exe" "%~dp0ai-fit\scripts\run_local.py"
  echo Internet QR requires the live connection setup.
)
pause
