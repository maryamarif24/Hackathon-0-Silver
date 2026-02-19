@echo off
echo ========================================
echo Gmail Watcher - Manual Installation
echo ========================================
echo.
echo STEP 1: Open Task Scheduler
echo    Press Win+R, type: taskschd.msc
echo    Press Enter
echo.
echo STEP 2: Import Task
echo    Click "Action" menu
echo    Select "Import Task..."
echo    Browse to this file:
echo    %~dp0gmail_watcher_task.xml
echo.
echo STEP 3: Verify Settings
echo    Task Name: AI_Employee_Gmail_Watcher
echo    Trigger: Every 10 minutes
echo    Action: python -m src.cli.gmail_watcher_cli check --verbose
echo    Click OK
echo.
echo STEP 4: Test the Task
echo    Right-click the task
echo    Select "Run"
echo    Check Inbox folder for new gmail-*.md files
echo.
echo ========================================
echo Alternative: Command Line Installation
echo ========================================
echo.
echo Open Command Prompt as Administrator and run:
echo.
echo cd /d "%~dp0"
echo schtasks /create /tn "AI_Employee_Gmail_Watcher" /xml gmail_watcher_task.xml /f
echo.
pause
