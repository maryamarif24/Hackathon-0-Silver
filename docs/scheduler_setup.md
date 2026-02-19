# Windows Task Scheduler Setup

This document describes how to configure Windows Task Scheduler for automated execution of Silver Tier AI Employee components.

## Overview

Silver Tier AI Employee uses Windows Task Scheduler to run two main components automatically:

1. **Reasoning Loop**: Processes tasks, generates plans, executes approved actions
2. **Gmail Watcher**: Monitors Gmail inbox and creates tasks from emails

Both components run at configurable intervals (default: 10 minutes).

## Quick Setup

### Automated Setup (Recommended)

Run the PowerShell setup script as Administrator:

```powershell
# Setup all tasks with default settings (10-minute intervals)
.\scripts\setup_scheduler.ps1 -All

# Setup with custom intervals
.\scripts\setup_scheduler.ps1 -All -ReasoningInterval 5 -GmailInterval 15

# Setup only reasoning loop
.\scripts\setup_scheduler.ps1 -ReasoningLoop

# Setup only Gmail watcher
.\scripts\setup_scheduler.ps1 -GmailWatcher
```

### Manual Setup

If you prefer manual configuration, follow the steps below for each component.

## Reasoning Loop Setup

### Task Configuration

**Task Name**: `SilverTier-ReasoningLoop`

**Trigger**:
- Type: Daily
- Start: Today at current time
- Repeat task every: 10 minutes
- For a duration of: Indefinitely
- Stop task if it runs longer than: 2 minutes

**Action**:
- Program: `python`
- Arguments: `-m src.cli.silver_loop run`
- Start in: `D:\path\to\AI_Employee_Vault`

**Settings**:
- ✓ Allow task to be run on demand
- ✓ Run task as soon as possible after a scheduled start is missed
- ✓ If the task fails, restart every: 1 minute
- ✓ Attempt to restart up to: 3 times
- ✓ Stop the task if it runs longer than: 2 minutes
- ✓ If the running task does not end when requested, force it to stop
- Do not start a new instance (important for mutex)

### Manual Creation Steps

1. **Open Task Scheduler**:
   - Press `Win + R`
   - Type `taskschd.msc`
   - Press Enter

2. **Create Basic Task**:
   - Click "Create Basic Task" in right panel
   - Name: `SilverTier-ReasoningLoop`
   - Description: `Silver Tier AI Employee - Reasoning Loop`
   - Click Next

3. **Set Trigger**:
   - Select "Daily"
   - Click Next
   - Start: Today
   - Recur every: 1 days
   - Click Next

4. **Set Action**:
   - Select "Start a program"
   - Click Next
   - Program/script: `python`
   - Add arguments: `-m src.cli.silver_loop run`
   - Start in: `D:\path\to\AI_Employee_Vault`
   - Click Next

5. **Configure Repetition**:
   - Check "Open the Properties dialog for this task when I click Finish"
   - Click Finish
   - In Properties dialog, go to "Triggers" tab
   - Double-click the trigger
   - Check "Repeat task every"
   - Select "10 minutes"
   - For a duration of: "Indefinitely"
   - Click OK

6. **Configure Settings**:
   - Go to "Settings" tab
   - Configure as listed above
   - Click OK

## Gmail Watcher Setup

### Task Configuration

**Task Name**: `SilverTier-GmailWatcher`

**Trigger**:
- Type: Daily
- Start: Today at current time
- Repeat task every: 10 minutes
- For a duration of: Indefinitely
- Stop task if it runs longer than: 2 minutes

**Action**:
- Program: `python`
- Arguments: `-m src.cli.gmail_watcher_cli check`
- Start in: `D:\path\to\AI_Employee_Vault`

**Settings**:
- Same as Reasoning Loop
- ✓ Run only if network is available (important for Gmail)

### Manual Creation Steps

Follow the same steps as Reasoning Loop, but use:
- Task Name: `SilverTier-GmailWatcher`
- Arguments: `-m src.cli.gmail_watcher_cli check`

## Verification

### Check Task Status

Using PowerShell script:
```powershell
.\scripts\setup_scheduler.ps1 -Status
```

Using Task Scheduler:
1. Open Task Scheduler
2. Find tasks starting with "SilverTier-"
3. Check "Status" column (should be "Ready")
4. Check "Last Run Time" and "Last Run Result"

### Test Manual Execution

1. Open Task Scheduler
2. Right-click task
3. Select "Run"
4. Check logs for execution:
   - `logs/silver_loop.log`
   - `logs/gmail_watcher.log`

### Monitor Automatic Execution

1. Wait for scheduled time
2. Check Task Scheduler for "Last Run Time"
3. Verify logs updated
4. Check for new tasks/approvals

## Configuration

### Adjusting Intervals

**Via PowerShell Script**:
```powershell
# Change reasoning loop to 5 minutes
.\scripts\setup_scheduler.ps1 -ReasoningLoop -ReasoningInterval 5

# Change Gmail watcher to 15 minutes
.\scripts\setup_scheduler.ps1 -GmailWatcher -GmailInterval 15
```

**Via Task Scheduler**:
1. Open Task Scheduler
2. Right-click task → Properties
3. Go to "Triggers" tab
4. Double-click trigger
5. Change "Repeat task every" value
6. Click OK

### Custom Python Path

If Python is not in system PATH:

```powershell
.\scripts\setup_scheduler.ps1 -All -PythonPath "C:\Python311\python.exe"
```

Or manually in Task Scheduler:
1. Edit task action
2. Change Program/script to full Python path
3. Example: `C:\Python311\python.exe`

## Troubleshooting

### Task Not Running

**Check**:
1. Task status is "Ready" (not "Disabled")
2. Trigger is enabled
3. Python path is correct
4. Working directory is correct
5. User has permissions

**Solution**:
1. Right-click task → Properties
2. Go to "General" tab
3. Ensure "Run whether user is logged on or not" is NOT checked (for testing)
4. Check "Run with highest privileges" if needed

### Task Runs But Fails

**Check logs**:
- `logs/silver_loop.log`
- `logs/gmail_watcher.log`
- `logs/errors.log`

**Common issues**:
1. Python not found → Use full Python path
2. Module not found → Check working directory
3. Permission denied → Run as administrator
4. Lock timeout → Previous instance still running

### Multiple Instances Running

**Symptoms**:
- "Lock timeout" errors
- Tasks taking longer than expected

**Solution**:
1. Change task settings
2. "If the task is already running" → "Do not start a new instance"
3. This prevents concurrent execution

### Task History Not Showing

**Enable task history**:
1. Open Task Scheduler
2. Click "Enable All Tasks History" in right panel
3. Wait a few minutes
4. Refresh view

## Best Practices

### Interval Selection

**Reasoning Loop**:
- **5 minutes**: High-priority tasks, frequent approvals
- **10 minutes**: Balanced (recommended)
- **15 minutes**: Low-priority tasks, infrequent approvals
- **30 minutes**: Very low activity

**Gmail Watcher**:
- **5 minutes**: High email volume, urgent responses
- **10 minutes**: Balanced (recommended)
- **15 minutes**: Low email volume
- **30 minutes**: Occasional email monitoring

### Resource Management

1. **Don't set intervals too low** (< 5 minutes)
   - Increases system load
   - May cause overlapping executions
   - Minimal benefit for most use cases

2. **Monitor system resources**
   - Check CPU usage in Task Manager
   - Monitor disk I/O for logs
   - Watch network usage for Gmail

3. **Clean up logs periodically**
   - Logs can grow large over time
   - Archive or delete old logs
   - Consider log rotation

### Security

1. **Run as current user** (not SYSTEM)
   - Easier debugging
   - Access to user credentials
   - Proper file permissions

2. **Don't store passwords in task**
   - Use config files (in .gitignore)
   - Use environment variables
   - Rotate credentials regularly

3. **Limit task permissions**
   - Don't run with highest privileges unless needed
   - Use least privilege principle
   - Audit task actions regularly

## Advanced Configuration

### Running on Startup

To run tasks immediately on system startup:

1. Open Task Scheduler
2. Edit task → Triggers tab
3. Add new trigger
4. Begin the task: "At startup"
5. Delay task for: 1 minute (allow system to initialize)

### Running on User Login

To run tasks when user logs in:

1. Edit task → Triggers tab
2. Add new trigger
3. Begin the task: "At log on"
4. Specific user: [Your username]

### Email Notifications

To receive email notifications on task failure:

1. Edit task → Actions tab
2. Add new action
3. Action: "Send an e-mail"
4. Configure SMTP settings
5. Note: Deprecated in newer Windows versions

### Event Log Integration

Tasks automatically log to Windows Event Log:

1. Open Event Viewer
2. Windows Logs → Application
3. Filter by Source: "Task Scheduler"
4. Look for task name in description

## Maintenance

### Regular Checks

**Weekly**:
- Verify tasks running successfully
- Check log file sizes
- Review approval queue

**Monthly**:
- Review task history
- Clean up old logs
- Update credentials if needed
- Check for system updates

### Updating Tasks

When updating Silver Tier code:

1. Stop scheduled tasks temporarily
2. Update code (git pull, etc.)
3. Test manually first
4. Re-enable scheduled tasks
5. Monitor for issues

### Backup

Backup task configurations:

```powershell
# Export task
schtasks /query /tn "SilverTier-ReasoningLoop" /xml > reasoning_loop_backup.xml

# Import task
schtasks /create /tn "SilverTier-ReasoningLoop" /xml reasoning_loop_backup.xml
```

## Removal

### Using PowerShell Script

```powershell
# Remove all tasks
.\scripts\setup_scheduler.ps1 -Remove -All

# Remove specific task
.\scripts\setup_scheduler.ps1 -Remove -ReasoningLoop
```

### Manual Removal

1. Open Task Scheduler
2. Find task in task list
3. Right-click → Delete
4. Confirm deletion

## Alternative: Continuous Mode

Instead of scheduled tasks, run components continuously:

**Reasoning Loop**:
```bash
python -m src.cli.silver_loop continuous --interval 600
```

**Gmail Watcher**:
```bash
python -m src.cli.gmail_watcher_cli watch --interval 600
```

**Pros**:
- Simpler setup
- More responsive
- Better for development

**Cons**:
- Must keep terminal open
- No automatic restart on failure
- Harder to manage multiple components

## Support

### Task Scheduler Issues

- Windows Task Scheduler documentation
- Event Viewer for detailed logs
- Task history for execution details

### Silver Tier Issues

- Check `logs/` directory
- Review `logs/audit.jsonl`
- Run validation scripts
- Test components manually first

## Examples

### Development Setup

For development with frequent testing:

```powershell
# Short intervals for quick feedback
.\scripts\setup_scheduler.ps1 -All -ReasoningInterval 2 -GmailInterval 5
```

### Production Setup

For production with stable operation:

```powershell
# Standard intervals
.\scripts\setup_scheduler.ps1 -All -ReasoningInterval 10 -GmailInterval 10
```

### Low-Activity Setup

For low email volume and infrequent tasks:

```powershell
# Longer intervals to reduce resource usage
.\scripts\setup_scheduler.ps1 -All -ReasoningInterval 30 -GmailInterval 30
```
