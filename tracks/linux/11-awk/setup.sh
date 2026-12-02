set -e
rm -rf /srv/data/ps.txt /home/learner/rss_by_user /home/learner/hot && mkdir -p /srv/data /root/.gym && chmod 700 /root/.gym
awk -v seed="$RANDOM" 'BEGIN {
  srand(seed); split("root www-data postgres alice bob redis", u, " ")
  split("nginx postgres python3 node java redis-server sshd cron bash rsync", c, " ")
  print "USER PID %CPU %MEM RSS COMMAND"
  for (i = 0; i < 120; i++) {
    cpu = (i % 17 == 0) ? "50.0" : sprintf("%.1f", rand() < .15 ? 50 + rand()*49 : rand()*49)
    printf "%s %d %s %.1f %d %s\n", u[1+int(rand()*6)], 100+i*7+int(rand()*6), cpu, rand()*20, 1000+int(rand()*900000), c[1+int(rand()*10)]
  }
}' > /srv/data/ps.txt
awk 'NR>1 { s[$1] += $5 } END { for (k in s) print k, s[k] }' /srv/data/ps.txt | sort -k2,2nr > /root/.gym/11.rss
awk 'NR>1 && $3+0 > 50 { print $6 }' /srv/data/ps.txt > /root/.gym/11.hot
chmod -R a+rX /srv/data
