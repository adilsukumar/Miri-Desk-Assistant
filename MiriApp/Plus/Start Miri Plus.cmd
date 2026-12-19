@echo off
cd /d "%~dp0"
title Miri Plus - Local companion
echo Starting Miri. Keep this window open until you quit the app.
set "MIRI_PY=python.exe"
if exist "C:\Python311\python.exe" set "MIRI_PY=C:\Python311\python.exe"
if exist ".venv\Scripts\python.exe" set "MIRI_PY=.venv\Scripts\python.exe"
"%MIRI_PY%" -B miri.py
if errorlevel 1 pause
