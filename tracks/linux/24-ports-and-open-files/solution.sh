port=$(ss -ltnH | awk '{n = split($4, a, ":"); p = a[n]} p >= 20000 && p <= 29999 {print p}')
curl -s "http://127.0.0.1:$port/" > ~/answer
sudo lsof -t /srv/locks/db.lock > ~/holder
