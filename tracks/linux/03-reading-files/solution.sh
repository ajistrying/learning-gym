k=$(head -n 1 /srv/logs/server.log | grep -o '[0-9]*$')
sed -n "${k}p" /srv/logs/server.log > ~/line
wc -l < /srv/logs/server.log > ~/count
