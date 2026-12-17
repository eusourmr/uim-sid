@echo off
cd /d "%~dp0.."
py -3 -B core/welcome.py %*
if errorlevel 1 pause
