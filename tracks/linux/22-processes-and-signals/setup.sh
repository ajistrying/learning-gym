set -e
pkill -9 -x hog || true; pkill -9 -x stubborn || true; pkill -9 -x reloader || true
rm -f /tmp/reloader.log
cat > /usr/local/bin/hog <<'X'
#!/bin/bash
# burns ~10-20% of one core for 10 minutes, then idles (still named hog) so an abandoned mission can't run away
while [ $SECONDS -lt 600 ]; do for i in $(seq 1 20000); do :; done; sleep 0.1; done
while :; do sleep 60; done
X
cat > /usr/local/bin/stubborn <<'X'
#!/bin/bash
trap '' TERM INT HUP QUIT
while :; do sleep 1; done
X
cat > /usr/local/bin/reloader <<'X'
#!/bin/bash
trap 'echo "reloaded at $(date +%T)" >> /tmp/reloader.log' HUP
while :; do sleep 1 & wait $!; done
X
chmod 755 /usr/local/bin/hog /usr/local/bin/stubborn /usr/local/bin/reloader
for p in hog stubborn reloader; do
  setsid -f setpriv --reuid learner --regid learner --init-groups /usr/local/bin/$p </dev/null >/dev/null 2>&1
done
sleep 0.5
