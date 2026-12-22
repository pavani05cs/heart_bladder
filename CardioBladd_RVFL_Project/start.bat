@echo off
cd /d "%~dp0"
title CardioBladd-RVFL Clinical Diagnostic System
echo ======================================================================
echo   Launching CardioBladd-RVFL Clinical Decision Support System
echo   Research by M. Mounika, Pavani Ravulapalli, Karthik Kama, et al.
echo ======================================================================

set PYTHON_CMD="C:\Users\pavan\AppData\Local\Programs\Python\Python314\python.exe"

if exist %PYTHON_CMD% (
    %PYTHON_CMD% run.py
) else (
    python run.py
)

pause
