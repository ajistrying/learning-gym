# Scheduling with cron

**Why.** Backups at 3 am, log rotation, a health ping every few minutes: cron is the oldest and
still most common scheduler on Linux.

**First principles**
- Each user has a **crontab**, a table of jobs. `crontab -l` shows it, `crontab -e` edits it in
  your editor, `crontab file` *replaces* it with a file's contents.
- A line is five time fields then a command:
  ```
  # m   h   dom mon dow  command
  15    3   *   *   *    /home/learner/bin/backup.sh
  ```
  minute (0-59), hour (0-23), day of month (1-31), month (1-12), day of week (0-7, 0 and 7 = Sunday,
  or `mon`..`sun`). `*` any, `1-5` a range, `1,15` a list, `*/10` every 10th.
- Shortcuts: `@reboot`, `@daily`, `@hourly`.
- Jobs run with a **tiny environment** (minimal PATH, no `.bashrc`, `/bin/sh`), so use absolute paths.
  Output is mailed or lost: append `>> /path/log 2>&1` in real life.
- **Don't clobber existing entries.** A safe non-interactive edit:
  `(crontab -l; echo '...new line...') | crontab -`
- In this sandbox the cron daemon isn't running (no init system), so jobs won't actually fire;
  the checker reads your crontab. `sudo service cron start` would start it.

## Mission
Your crontab already has an `@reboot` entry: **keep it**. Add two jobs:

1. Run `/home/learner/bin/rotate.sh` **every day at 03:15**.
2. Run `/home/learner/bin/ping.sh` **every 10 minutes, Monday to Friday only**.

Use those absolute paths as the command.
