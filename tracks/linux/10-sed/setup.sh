set -e
H=/home/learner; rm -f $H/app.conf $H/app.conf.bak $H/new_port && mkdir -p /root/.gym && chmod 700 /root/.gym
N=$((9000 + RANDOM % 900)); echo $N > $H/new_port
printf '%s\n' '# shop service config' 'name = shop' 'port = 8080' 'debug = true' '' \
  'host = 0.0.0.0' '   ' 'debug_sql = true' 'log_level = info  # debug for more' 'trace_id = 0x0y0z0' \
  '' 'allowed = 0.0.0.0/0' 'admin_debug = false' > $H/app.conf
printf '%s\n' '# shop service config' 'name = shop' "port = $N" '# debug = true' \
  'host = 127.0.0.1' '# debug_sql = true' 'log_level = info  # debug for more' 'trace_id = 0x0y0z0' \
  'allowed = 127.0.0.1/0' 'admin_debug = false' > /root/.gym/10.expected
chown learner:learner $H/app.conf $H/new_port
