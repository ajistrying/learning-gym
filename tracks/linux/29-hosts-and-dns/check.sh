[ "$(getent hosts intranet.gym | awk '{print $1}' | head -n1)" = 127.0.0.1 ] || { echo "intranet.gym does not resolve to 127.0.0.1 (getent hosts intranet.gym)"; exit 1; }
grep -q "$(cat /root/.gym/29.token)" /home/learner/intranet.txt 2>/dev/null || { echo "~/intranet.txt doesn't contain the intranet's response"; exit 1; }
