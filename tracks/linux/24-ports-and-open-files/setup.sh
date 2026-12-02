set -e
pkill -f /opt/svc/listener.py || true; pkill -f /opt/dbsync/worker.py || true
rm -rf /opt/svc /opt/dbsync /srv/locks /home/learner/answer /home/learner/holder
mkdir -p /opt/svc /opt/dbsync /srv/locks /root/.gym && chmod 700 /root/.gym
cat > /opt/svc/listener.py <<'X'
import http.server, os
body = open(os.environ["BODYFILE"]).read().encode()
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass
http.server.HTTPServer(("127.0.0.1", int(os.environ["PORT"])), H).serve_forever()
X
cat > /opt/dbsync/worker.py <<'X'
import os, time
f = open(os.environ["LOCK"], "a")
open(os.environ["PIDFILE"], "w").write(str(os.getpid()))
while True: time.sleep(3600)
X
head -c 32 /dev/urandom | md5sum | cut -c1-18 > /root/.gym/24.answer
echo "wrong port, keep looking" > /root/.gym/24.decoy
P=$((20000 + RANDOM % 10000)); D1=$((10000 + RANDOM % 9000)); D2=$((30000 + RANDOM % 9000))
start() { setsid -f env "$@" </dev/null >/dev/null 2>&1; }
start PORT=$P  BODYFILE=/root/.gym/24.answer python3 /opt/svc/listener.py
start PORT=$D1 BODYFILE=/root/.gym/24.decoy  python3 /opt/svc/listener.py
start PORT=$D2 BODYFILE=/root/.gym/24.decoy  python3 /opt/svc/listener.py
i=0; for l in cache queue db sessions; do
  start LOCK=/srv/locks/$l.lock PIDFILE=/root/.gym/24.$l.pid python3 /opt/dbsync/worker.py
done
for _ in $(seq 50); do [ -s /root/.gym/24.db.pid ] && ss -ltn | grep -q ":$P " && break; sleep 0.1; done
