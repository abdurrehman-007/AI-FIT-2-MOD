@echo off
setlocal
cd /d "%~dp0ai-fit"
"%~dp0ai-fit\.gpu-runtime\Scripts\python.exe" -u "%~dp0ai-fit\scripts\run_live.py"
pause
