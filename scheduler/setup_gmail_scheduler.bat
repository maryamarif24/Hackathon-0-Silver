@echo off
REM Setup Gmail Watcher Scheduled Task
REM Run this as Administrator

echo ========================================
echo Gmail Watcher - Task Scheduler Setup
echo ========================================
echo.

REM Check if running as administrator
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: This script must be run as Administrator
    echo Right-click and select "Run as administrator"
    pause
    exit /b 1
)

echo Creating scheduled task: AI_Employee_Gmail_Watcher
echo Task will run every 10 minutes
echo.

REM Delete existing task if it exists
schtasks /query /tn "AI_Employee_Gmail_Watcher" >nul 2>&1
if %errorLevel% equ 0 (
    echo Deleting existing task...
    schtasks /delete /tn "AI_Employee_Gmail_Watcher" /f
)

REM Create new task from XML
schtasks /create /tn "AI_Employee_Gmail_Watcher" /xml "%~dp0gmail_watcher_task.xml"

if %errorLevel% equ 0 (
    echo.
    echo SUCCESS: Gmail Watcher scheduled task created!
    echo.
    echo Task Details:
    echo   Name: AI_Employee_Gmail_Watcher
    echo   Interval: Every 10 minutes
    echo   Command: python -m src.cli.gmail_watcher_cli check --verbose
    echo.
    echo To verify the task:
    echo   schtasks /query /tn "AI_Employee_Gmail_Watcher"
    echo.
    echo To run the task manually:
    echo   schtasks /run /tn "AI_Employee_Gmail_Watcher"
    echo.
    echo To disable the task:
    echo   schtasks /change /tn "AI_Employee_Gmail_Watcher" /disable
    echo.
    echo To delete the task:
    echo   schtasks /delete /tn "AI_Employee_Gmail_Watcher" /f
    echo.
) else (
    echo.
    echo ERROR: Failed to create scheduled task
    echo Check the XML file and try again
    echo.
)

pause
