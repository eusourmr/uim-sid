@echo off
cd /d "%~dp0.."
if "%~1"=="" (py -3 -B core/doctor.py --self-test) else (py -3 -B core/observer.py %*)
