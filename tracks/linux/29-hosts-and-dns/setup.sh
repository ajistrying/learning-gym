set -e
pkill -f /opt/intranet/server.py || true
rm -rf /opt/intranet /home/learner/intranet.txt && mkdir -p /opt/intranet /root/.gym && chmod 700 /root/.gym
grep -v 'intranet\.gym' /etc/hosts > /tmp/gym29.hosts || true; cat /tmp/gym29.hosts > /etc/hosts; rm -f /tmp/gym29.hosts
head -c 32 /dev/urandom | md5sum | cut -c1-20 > /root/.gym/29.token
cat > /opt/intranet/server.py <<'X'
import http.server
TOKEN = open("/root/.gym/29.token").read().strip()
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        ok = (self.headers.get("Host") or "").split(":")[0] == "intranet.gym"
        body = f"intranet secret: {TOKEN}\n" if ok else "421 this server only answers to the name intranet.gym\n"
        self.send_response(200 if ok else 421); self.end_headers(); self.wfile.write(body.encode())
    def log_message(self, *a): pass
http.server.HTTPServer(("127.0.0.1", 8029), H).serve_forever()
X
setsid -f python3 /opt/intranet/server.py </dev/null >/dev/null 2>&1
for _ in $(seq 50); do curl -s -o /dev/null http://127.0.0.1:8029/ && break; sleep 0.1; done
