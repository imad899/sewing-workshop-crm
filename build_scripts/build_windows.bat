@echo off
REM =============================================================================
REM Build Script for Sewing Workshop CRM - Windows
REM =============================================================================
REM This script builds the application as a standalone executable for Windows.
REM
REM Prerequisites:
REM   - Python 3.8+
REM   - pip
REM
REM Usage:
REM   build_windows.bat
REM =============================================================================

echo ==============================================
echo   Sewing Workshop CRM - Windows Build Script
echo ==============================================
echo.

REM Navigate to project root
cd /d "%~dp0.."
set PROJECT_DIR=%CD%

echo Project directory: %PROJECT_DIR%
echo.

REM Check Python version
echo Checking Python version...
python --version
if errorlevel 1 (
    echo ERROR: Python not found! Please install Python 3.8+
    pause
    exit /b 1
)
echo.

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/upgrade dependencies
echo Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt
echo.

REM Clean previous builds
echo Cleaning previous builds...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist
if exist "__pycache__" rmdir /s /q __pycache__
echo.

REM Check if icon.ico exists, if not convert from png
if not exist "assets\icon.ico" (
    echo NOTE: icon.ico not found. Using icon.png instead.
    echo For best results on Windows, convert icon.png to icon.ico
    echo.
)

REM Build the executable
echo Building executable...
if exist "assets\icon.ico" (
    pyinstaller --name "Sewing Workshop CRM" --onefile --windowed --add-data "assets;assets" --icon "assets\icon.ico" --hidden-import "PyQt5.sip" --exclude-module tkinter --exclude-module matplotlib --exclude-module numpy --clean main.py
) else (
    pyinstaller --name "Sewing Workshop CRM" --onefile --windowed --add-data "assets;assets" --hidden-import "PyQt5.sip" --exclude-module tkinter --exclude-module matplotlib --exclude-module numpy --clean main.py
)

echo.
echo Build complete!
echo.
echo Executable location: %PROJECT_DIR%\dist\Sewing Workshop CRM.exe
echo.

REM Show file info
echo File information:
dir "dist\Sewing Workshop CRM.exe"
echo.

REM Deactivate virtual environment
call venv\Scripts\deactivate.bat

echo ==============================================
echo   Build finished successfully!
echo ==============================================
echo.
echo To run the application:
echo   dist\"Sewing Workshop CRM.exe"
echo.
pause
