# Final capstone: the shop is down

**Why.** Real incidents are never one problem. They are three small ones stacked, each hiding the
next. This mission uses almost everything from this track.

**Method**
1. **Reproduce** the symptom: `curl -s http://127.0.0.1:8080/health`.
2. **Read** what the system tells you: the start script, the app's error log, the config.
   `cat`, `less`, `tail` are your friends; `ls -l` for permissions.
3. **One hypothesis, one change, re-test.** Fixing three things at once hides which one mattered.
4. **Look at the machine**: `ps aux`, `sudo ss -ltnp` (who owns that port?), `df -h`/`du`.
5. **Write it down**: what was wrong, what you changed.

**What you know about the service**
- Code: `/opt/shop/shop.py`. Config: `/etc/shop/shop.conf`. Logs: `/var/log/shop/`.
- It is started with `sudo /opt/shop/start.sh`, which backgrounds the app with nohup, sends its
  output to `/var/log/shop/shop.err`, and writes its PID to `/run/shop/shop.pid`.
  (No systemd here: this is the pidfile pattern from the services lesson.)
- The load balancer health-checks **port 8080**, path `/health`, and expects `OK`.
- Everything is root-owned: use `sudo`. Don't delete the service's logs (auditors want the files);
  emptying them is fine. Don't modify `shop.py`.

## Mission
Get the shop healthy:

1. `curl -s http://127.0.0.1:8080/health` returns `OK`, served by `shop.py`.
2. `/run/shop/shop.pid` contains the PID of the running `shop.py` process.
3. `~/incident.txt`: the **first line** is the PID of the process that was blocking the shop's port.
   Below it, write a few lines on what you found (free text).
