set -e
rm -rf /srv/app /home/learner/errors && mkdir -p /srv/app /root/.gym && chmod 700 /root/.gym
awk -v seed="$RANDOM" -v out=/root/.gym/06.expected 'BEGIN {
  srand(seed)
  split("INFO INFO WARN ERROR error ERROR DEBUG", lv, " ")
  split("payment failed|db timeout|retry after error|healthcheck failed|cache miss|login ok|disk slow", msg, "|")
  split("alice bob carol dave erin", us, " ")
  for (i = 0; i < 1800; i++) {
    l = lv[1+int(rand()*7)]; m = msg[1+int(rand()*7)]
    r = rand(); d = (r < .15) ? 3 : (r < .3) ? 5 : 4
    c = sprintf("%0" d "d", int(rand()*10^d))
    line = sprintf("2024-06-%02dT%02d:%02d:%02d %s [worker-%d] %s code=E%s user=%s", 1+int(rand()*28),
      int(rand()*24), int(rand()*60), int(rand()*60), l, int(rand()*8), m, c, us[1+int(rand()*5)])
    print line
    if ((l == "ERROR" || l == "error") && d == 4 && m !~ /healthcheck/) print line > out
  }
}' > /srv/app/app.log
chmod -R a+rX /srv/app
