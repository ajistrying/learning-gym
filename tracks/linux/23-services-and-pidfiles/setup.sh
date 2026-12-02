set -e
pkill -9 -x tickd || true
rm -f /home/learner/tickd.pid /home/learner/tickd.log /home/learner/nohup.out
cat > /usr/local/bin/tickd <<'X'
#!/bin/bash
while :; do echo "tick $(date +%T)"; sleep 1; done
X
chmod 755 /usr/local/bin/tickd
