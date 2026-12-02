set -e
rm -rf /srv/logs /home/learner/line /home/learner/count && mkdir -p /srv/logs /root/.gym && chmod 700 /root/.gym
N=$((4000 + RANDOM % 6000)); K=$((100 + RANDOM % (N - 200)))
awk -v n="$N" -v k="$K" -v seed="$RANDOM" 'BEGIN {
  srand(seed); split("INFO INFO INFO WARN DEBUG ERROR", lv, " ")
  print "# NOTE: the line you are looking for is line " k
  for (i = 2; i <= n; i++)
    printf "2024-06-%02d %02d:%02d:%02d %s worker-%d checksum=%08x\n", 1+int(rand()*28), int(rand()*24),
      int(rand()*60), int(rand()*60), lv[1+int(rand()*6)], int(rand()*16), int(rand()*4294967295)
}' > /srv/logs/server.log
sed -n "${K}p" /srv/logs/server.log > /root/.gym/03.line
echo "$N" > /root/.gym/03.count
chmod -R a+rX /srv/logs
