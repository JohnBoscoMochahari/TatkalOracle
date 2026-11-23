@echo off
title Tatkal Oracle — Indian Railways AI Engine
echo.
echo  ====================================================
echo   Tatkal Oracle Intelligence Engine v2.0
echo   Indian Railways Waitlist Confirmation Forecaster
echo  ====================================================
echo.

REM Check local runtime
if not exist "py_runtime\python.exe" (
    echo [ERROR] Python runtime not found in py_runtime\
    echo         Please contact your project maintainer.
    pause
    exit /b 1
)

echo [*] Starting Tatkal Oracle server...
echo [*] Open your browser at: http://127.0.0.1:8000
echo [*] Classic UI:            http://127.0.0.1:8000/classic
echo [*] API Docs:              http://127.0.0.1:8000/docs
echo.
echo Press Ctrl+C to stop the server.
echo.

py_runtime\python.exe -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload

pause
                   