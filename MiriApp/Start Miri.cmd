@echo off
cd /d "%~dp0"
title Miri - Local companion
echo Starting Miri. Keep this window open until you quit the app.
"C:\Python311\python.exe" -B miri.py
if errorlevel 1 pause
