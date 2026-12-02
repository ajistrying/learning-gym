set -e
pkill -f /opt/gymapi/api.py || true
rm -rf /opt/gymapi /home/learner/status /home/learner/token && mkdir -p /opt/gymapi /root/.gym && chmod 700 /root/.gym
head -c 32 /dev/urandom | md5sum | cut -c1-24 > /root/.gym/28.token
cat > /opt/gymapi/api.py <<'X'
import http.server, json
TOKEN = open("/root/.gym/28.token").read().strip()
class H(http.server.BaseHTTPRequestHandler):
    def reply(self, code, body, ctype="text/plain", extra=()):
        data = (body if isinstance(body, str) else json.dumps(body)) + "\n"
        self.send_response(code)
        self.send_header("Content-Type", ctype if isinstance(body, str) else "application/json")
        for k, v in extra: self.send_header(k, v)
        self.end_headers(); self.wfile.write(data.encode())
    def do_GET(self):
        if self.path == "/": self.reply(200, "Welcome to the gym API. Start with GET /api/hello")
        elif self.path == "/api/hello": self.reply(301, "", extra=[("Location", "/api/v2/hello")])
        elif self.path == "/api/v2/hello":
            self.reply(200, {"message": "hi!", "next": "POST /api/token with header 'X-Agent: gym' and JSON body {\"user\": \"learner\"}"})
        else: self.reply(404, "not found")
    def do_POST(self):
        if self.path != "/api/token": return self.reply(404, "not found")
        if self.headers.get("X-Agent") != "gym": return self.reply(403, {"error": "missing or wrong X-Agent header"})
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        try: data = json.loads(raw)
        except Exception: return self.reply(400, {"error": "body must be JSON"})
        if not isinstance(data, dict) or data.get("user") != "learner":
            return self.reply(400, {"error": "JSON body must be {\"user\": \"learner\"}"})
        self.reply(200, {"token": TOKEN, "note": "well done"})
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", 8028), H).serve_forever()
X
setsid -f python3 /opt/gymapi/api.py </dev/null >/dev/null 2>&1
for _ in $(seq 50); do curl -s -o /dev/null http://127.0.0.1:8028/ && break; sleep 0.1; done
