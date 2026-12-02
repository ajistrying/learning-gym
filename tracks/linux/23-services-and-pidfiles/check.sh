H=/home/learner
pid=$(tr -d ' \n' < $H/tickd.pid 2>/dev/null)
[ -n "$pid" ] || { echo "~/tickd.pid is missing or empty"; exit 1; }
[ -r /proc/$pid/status ] && ! grep -q '^State:.*Z' /proc/$pid/status || { echo "no live process with PID $pid (stale pidfile?)"; exit 1; }
[ "$(cat /proc/$pid/comm)" = tickd ] || { echo "PID $pid is '$(cat /proc/$pid/comm)', not tickd itself"; exit 1; }
grep -q tick $H/tickd.log 2>/dev/null || { echo "~/tickd.log has no ticks: is the output redirected there?"; exit 1; }
ign=$(awk '/^SigIgn/ {print $2}' /proc/$pid/status)
sid=$(ps -o sid= -p $pid | tr -d ' ')
(( 0x$ign & 1 )) || [ "$sid" = "$pid" ] || { echo "tickd isn't detached: start it with nohup or setsid"; exit 1; }
