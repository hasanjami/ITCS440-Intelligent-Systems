@echo off
cd /d "%~dp0"
title ITCS440 - Hasan Jawad Ali Abbas
echo ============================================
echo  ITCS440 Intelligent Systems
echo  Hasan Jawad Ali Abbas   ID: 202203753
echo ============================================
echo.

set "PY="
where py >nul 2>&1 && set "PY=py -3"
if not defined PY (
  where python >nul 2>&1 && set "PY=python"
)
if not defined PY (
  echo Python was not found.
  echo Install Python 3.11 or newer from https://www.python.org/downloads/
  echo Tick "Add python.exe to PATH" during installation, then run this file again.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo Preparing the program. This runs once and can take a few minutes.
  %PY% -m venv .venv
  if errorlevel 1 (
    echo Could not create the Python environment.
    pause
    exit /b 1
  )
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 (
    echo Could not install the required libraries.
    pause
    exit /b 1
  )
)

echo.
echo Type 1 to 8 to open a system. Type 9 to run every example. Type 0 to exit.
echo.
".venv\Scripts\python.exe" main.py
echo.
pause
