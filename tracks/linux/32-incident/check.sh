alive() { [ -r /proc/$1/status ] && ! grep -q '^State:.*Z' /proc/$1/status; }
[ "$(curl -s -m 3 http://127.0.0.1:8080/health)" = OK ] || { echo "health check fails: curl -s http://127.0.0.1:8080/health doesn't return OK"; exit 1; }
pid=$(tr -d ' \n' < /run/shop/shop.pid 2>/dev/null)
[ -n "$pid" ] && alive "$pid" && tr '\0' ' ' < /proc/$pid/cmdline | grep -q /opt/shop/shop.py || { echo "/run/shop/shop.pid doesn't hold the PID of a running shop.py (start it with start.sh)"; exit 1; }
[ "$(ss -ltnpH 'sport = :8080' | grep -o 'pid=[0-9]*' | head -n1 | cut -d= -f2)" = "$pid" ] || { echo "port 8080 isn't served by the shop.py in the pidfile"; exit 1; }
[ -f /var/log/shop/shop.log ] || { echo "/var/log/shop/shop.log was deleted; the auditors needed that file"; exit 1; }
rogue=$(cat /root/.gym/32.rogue)
[ "$(head -n1 /home/learner/incident.txt 2>/dev/null | tr -d ' ')" = "$rogue" ] || { echo "first line of ~/incident.txt should be the PID of the process that blocked the port"; exit 1; }
