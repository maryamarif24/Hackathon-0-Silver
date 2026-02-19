# Windows Task Scheduler Setup Script for Silver Tier AI Employee
# Creates scheduled tasks for reasoning loop and Gmail watcher

param(
    [switch]$ReasoningLoop,
    [switch]$GmailWatcher,
    [switch]$All,
    [switch]$Remove,
    [switch]$Status,
    [int]$ReasoningInterval = 10,  # minutes
    [int]$GmailInterval = 10,      # minutes
    [string]$PythonPath = "python"
)

# Get script directory and vault root
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$VaultRoot = Split-Path -Parent $ScriptDir

Write-Host "=" * 60
Write-Host "Silver Tier AI Employee - Task Scheduler Setup"
Write-Host "=" * 60
Write-Host ""

# Function to check if running as administrator
function Test-Administrator {
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

# Function to create scheduled task
function New-SilverTierTask {
    param(
        [string]$TaskName,
        [string]$Description,
        [string]$Arguments,
        [int]$IntervalMinutes
    )

    Write-Host "Creating scheduled task: $TaskName"
    Write-Host "  Interval: $IntervalMinutes minutes"
    Write-Host "  Command: $PythonPath $Arguments"
    Write-Host ""

    # Check if task already exists
    $existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue

    if ($existingTask) {
        Write-Host "  Task already exists. Removing old task..."
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    }

    # Create action
    $action = New-ScheduledTaskAction `
        -Execute $PythonPath `
        -Argument $Arguments `
        -WorkingDirectory $VaultRoot

    # Create trigger (repeating every N minutes)
    $trigger = New-ScheduledTaskTrigger `
        -Once `
        -At (Get-Date) `
        -RepetitionInterval (New-TimeSpan -Minutes $IntervalMinutes) `
        -RepetitionDuration ([TimeSpan]::MaxValue)

    # Create settings
    $settings = New-ScheduledTaskSettingsSet `
        -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries `
        -StartWhenAvailable `
        -RunOnlyIfNetworkAvailable `
        -MultipleInstances IgnoreNew

    # Register task
    try {
        Register-ScheduledTask `
            -TaskName $TaskName `
            -Action $action `
            -Trigger $trigger `
            -Settings $settings `
            -Description $Description `
            -ErrorAction Stop | Out-Null

        Write-Host "  ✓ Task created successfully"
        return $true
    }
    catch {
        Write-Host "  ✗ Failed to create task: $_"
        return $false
    }
}

# Function to remove scheduled task
function Remove-SilverTierTask {
    param(
        [string]$TaskName
    )

    Write-Host "Removing scheduled task: $TaskName"

    $existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue

    if ($existingTask) {
        try {
            Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction Stop
            Write-Host "  ✓ Task removed successfully"
            return $true
        }
        catch {
            Write-Host "  ✗ Failed to remove task: $_"
            return $false
        }
    }
    else {
        Write-Host "  Task does not exist"
        return $true
    }
}

# Function to show task status
function Show-TaskStatus {
    param(
        [string]$TaskName
    )

    $task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue

    if ($task) {
        $info = Get-ScheduledTaskInfo -TaskName $TaskName

        Write-Host "Task: $TaskName"
        Write-Host "  State: $($task.State)"
        Write-Host "  Last Run: $($info.LastRunTime)"
        Write-Host "  Last Result: $($info.LastTaskResult)"
        Write-Host "  Next Run: $($info.NextRunTime)"
        Write-Host ""
    }
    else {
        Write-Host "Task: $TaskName"
        Write-Host "  Status: Not configured"
        Write-Host ""
    }
}

# Check administrator privileges
if (-not (Test-Administrator)) {
    Write-Host "⚠️  This script requires administrator privileges"
    Write-Host ""
    Write-Host "Please run PowerShell as Administrator and try again:"
    Write-Host "  1. Right-click PowerShell"
    Write-Host "  2. Select 'Run as Administrator'"
    Write-Host "  3. Run this script again"
    Write-Host ""
    exit 1
}

# Show status if requested
if ($Status) {
    Write-Host "Scheduled Task Status"
    Write-Host "-" * 60
    Write-Host ""

    Show-TaskStatus "SilverTier-ReasoningLoop"
    Show-TaskStatus "SilverTier-GmailWatcher"

    exit 0
}

# Remove tasks if requested
if ($Remove) {
    Write-Host "Removing Scheduled Tasks"
    Write-Host "-" * 60
    Write-Host ""

    if ($All -or $ReasoningLoop) {
        Remove-SilverTierTask "SilverTier-ReasoningLoop"
    }

    if ($All -or $GmailWatcher) {
        Remove-SilverTierTask "SilverTier-GmailWatcher"
    }

    Write-Host ""
    Write-Host "✓ Removal complete"
    exit 0
}

# Validate Python path
Write-Host "Validating Python installation..."
try {
    $pythonVersion = & $PythonPath --version 2>&1
    Write-Host "  ✓ Python found: $pythonVersion"
}
catch {
    Write-Host "  ✗ Python not found at: $PythonPath"
    Write-Host ""
    Write-Host "Please specify Python path with -PythonPath parameter"
    Write-Host "Example: -PythonPath 'C:\Python311\python.exe'"
    exit 1
}

Write-Host ""

# Create tasks
$success = $true

if ($All -or $ReasoningLoop) {
    Write-Host "Setting up Reasoning Loop"
    Write-Host "-" * 60
    Write-Host ""

    $result = New-SilverTierTask `
        -TaskName "SilverTier-ReasoningLoop" `
        -Description "Silver Tier AI Employee - Reasoning Loop (runs every $ReasoningInterval minutes)" `
        -Arguments "-m src.cli.silver_loop run" `
        -IntervalMinutes $ReasoningInterval

    if (-not $result) {
        $success = $false
    }

    Write-Host ""
}

if ($All -or $GmailWatcher) {
    Write-Host "Setting up Gmail Watcher"
    Write-Host "-" * 60
    Write-Host ""

    $result = New-SilverTierTask `
        -TaskName "SilverTier-GmailWatcher" `
        -Description "Silver Tier AI Employee - Gmail Watcher (runs every $GmailInterval minutes)" `
        -Arguments "-m src.cli.gmail_watcher_cli check" `
        -IntervalMinutes $GmailInterval

    if (-not $result) {
        $success = $false
    }

    Write-Host ""
}

# Show usage if no options specified
if (-not ($All -or $ReasoningLoop -or $GmailWatcher)) {
    Write-Host "Usage:"
    Write-Host "  Setup all tasks:"
    Write-Host "    .\setup_scheduler.ps1 -All"
    Write-Host ""
    Write-Host "  Setup specific tasks:"
    Write-Host "    .\setup_scheduler.ps1 -ReasoningLoop"
    Write-Host "    .\setup_scheduler.ps1 -GmailWatcher"
    Write-Host ""
    Write-Host "  Custom intervals:"
    Write-Host "    .\setup_scheduler.ps1 -All -ReasoningInterval 5 -GmailInterval 15"
    Write-Host ""
    Write-Host "  Custom Python path:"
    Write-Host "    .\setup_scheduler.ps1 -All -PythonPath 'C:\Python311\python.exe'"
    Write-Host ""
    Write-Host "  Remove tasks:"
    Write-Host "    .\setup_scheduler.ps1 -Remove -All"
    Write-Host ""
    Write-Host "  Show status:"
    Write-Host "    .\setup_scheduler.ps1 -Status"
    Write-Host ""
    exit 0
}

# Summary
Write-Host "=" * 60
Write-Host "Setup Summary"
Write-Host "=" * 60
Write-Host ""

if ($success) {
    Write-Host "✓ All tasks configured successfully"
    Write-Host ""
    Write-Host "Scheduled tasks are now active and will run automatically."
    Write-Host ""
    Write-Host "To view tasks:"
    Write-Host "  1. Open Task Scheduler (taskschd.msc)"
    Write-Host "  2. Look for tasks starting with 'SilverTier-'"
    Write-Host ""
    Write-Host "To check status:"
    Write-Host "  .\setup_scheduler.ps1 -Status"
    Write-Host ""
    Write-Host "To remove tasks:"
    Write-Host "  .\setup_scheduler.ps1 -Remove -All"
}
else {
    Write-Host "⚠️  Some tasks failed to configure"
    Write-Host ""
    Write-Host "Please check the error messages above and try again."
}

Write-Host ""
