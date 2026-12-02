set -e
H=/home/learner; rm -rf /srv/logs $H/top_ips $H/not_found $H/curl_count && mkdir -p /srv/logs /root/.gym && chmod 700 /root/.gym
counts=($(shuf -i 3-160 -n 30))
for i in "${!counts[@]}"; do echo "$((RANDOM % 223 + 1)).$((RANDOM % 256)).$((RANDOM % 256)).$i ${counts[i]}"; done > /root/.gym/25.ipcounts
awk -v seed="$RANDOM" -v cc=/root/.gym/25.curl 'BEGIN { srand(seed)
  np = split("/ /cart /login /api/items /api/orders /docs/curl-guide /static/app.js /admin /wp-login.php /old-page /favicon.ico", P, " ")
  nu = split("Mozilla/5.0 (X11; Linux x86_64) Firefox/126.0|curl/8.5.0|python-requests/2.31|Mozilla/5.0 (compatible; Googlebot/2.1)|Mozilla/5.0 (Macintosh) Safari/605.1|curl/7.88.1", U, "|")
  ns = split("200 200 200 200 304 404 500 301", S, " ") }
  { for (k = 0; k < $2; k++) {
      p = P[1+int(rand()*np)]; u = U[1+int(rand()*nu)]; s = S[1+int(rand()*ns)]
      if (p == "/wp-login.php" || p == "/old-page") s = 404
      if (u ~ /curl/) n++
      printf "%s - - [10/Jun/2024:%02d:%02d:%02d +0000] \"GET %s HTTP/1.1\" %s %d \"-\" \"%s\"\n", $1, int(rand()*24), int(rand()*60), int(rand()*60), p, s, int(rand()*9000), u } }
  END { print n > cc }' /root/.gym/25.ipcounts | shuf > /srv/logs/access.log
sort -k2,2nr /root/.gym/25.ipcounts | head -n 5 | awk '{print $2, $1}' > /root/.gym/25.top
awk '$9 == 404 {print $7}' /srv/logs/access.log | sort -u > /root/.gym/25.404
chmod -R a+rX /srv/logs
