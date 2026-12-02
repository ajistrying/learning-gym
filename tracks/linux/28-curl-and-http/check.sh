[ "$(tr -d ' \n' < /home/learner/status 2>/dev/null)" = 301 ] || { echo "~/status should hold the status code of GET /api/hello without following redirects"; exit 1; }
[ "$(tr -d ' \n"' < /home/learner/token 2>/dev/null)" = "$(cat /root/.gym/28.token)" ] || { echo "~/token is missing or isn't the token (just the string, no JSON)"; exit 1; }
