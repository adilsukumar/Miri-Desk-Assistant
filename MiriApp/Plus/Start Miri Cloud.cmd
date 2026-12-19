@echo off
cd /d "%~dp0"
title Miri - Cloud setup
set "MIRI_PY=python.exe"
if exist "C:\Python311\python.exe" set "MIRI_PY=C:\Python311\python.exe"
if exist ".venv\Scripts\python.exe" set "MIRI_PY=.venv\Scripts\python.exe"
"%MIRI_PY%" -B miri.py --cloud
if errorlevel 1 pause
