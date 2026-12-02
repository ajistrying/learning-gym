set -e
pkill -f /opt/shop/shop.py || true; pkill -f /opt/cache/warmup.py || true
rm -rf /opt/shop /opt/cache /etc/shop /var/log/shop /run/shop /home/learner/incident.txt
mkdir -p /opt/shop /opt/cache /etc/shop /var/log/shop /root/.gym && chmod 700 /root/.gym
cat > /opt/shop/shop.py <<'X'
import http.server, os, sys
LOG = "/var/log/shop/shop.log"
conf = {}
for line in open("/etc/shop/shop.conf"):
    line = line.split("#")[0].strip()
    if "=" in line:
        k, v = line.split("=", 1); conf[k.strip()] = v.strip()
if os.path.getsize(LOG) > 5 * 1024 * 1024:
    sys.exit("FATAL: /var/log/shop/shop.log is larger than 5 MiB (log quota exceeded); refusing to start")
port = int(conf.get("port", "0"))
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        ok = self.path == "/health"
        self.send_response(200 if ok else 404); self.end_headers()
        self.wfile.write(b"OK\n" if ok else b"not found\n")
    def log_message(self, fmt, *a):
        with open(LOG, "a") as f: f.write("%s %s\n" % (self.address_string(), fmt % a))
try:
    srv = http.server.HTTPServer(("127.0.0.1", port), H)
except OSError as e:
    sys.exit(f"FATAL: cannot listen on port {port}: {e}")
print(f"shop listening on 127.0.0.1:{port}", flush=True)
srv.serve_forever()
X
cat > /opt/shop/start.sh <<'X'
#!/bin/bash
# Start the shop in the background and record its PID.
mkdir -p /run/shop
nohup python3 /opt/shop/shop.py >> /var/log/shop/shop.err 2>&1 &
echo $! > /run/shop/shop.pid
echo "shop started with PID $(cat /run/shop/shop.pid) (check /var/log/shop/shop.err)"
X
chmod 644 /opt/shop/start.sh
printf '# shop configuration\n# the load balancer health-checks 127.0.0.1:8080/health\nport=8081\nworkers=4\n' > /etc/shop/shop.conf
yes '10.0.0.7 "GET /health HTTP/1.1" 200 -' | head -c 9000000 > /var/log/shop/shop.log
: > /var/log/shop/shop.err
cat > /opt/cache/warmup.py <<'X'
import http.server
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(503); self.end_headers(); self.wfile.write(b"cache warming up, try later\n")
    def log_message(self, *a): pass
http.server.HTTPServer(("127.0.0.1", 8080), H).serve_forever()
X
chmod 644 /opt/cache/warmup.py
setsid -f python3 /opt/cache/warmup.py </dev/null >/dev/null 2>&1
for _ in $(seq 50); do ss -ltn | grep -q '127.0.0.1:8080 ' && break; sleep 0.1; done
pgrep -f /opt/cache/warmup.py > /root/.gym/32.rogue
