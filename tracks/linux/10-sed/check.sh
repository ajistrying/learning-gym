[ -f /home/learner/app.conf ] || { echo "~/app.conf is gone"; exit 1; }
diff /root/.gym/10.expected /home/learner/app.conf >/tmp/.gym10 && exit 0
echo "~/app.conf isn't right yet. First difference (< expected, > yours):"; grep '^[<>]' /tmp/.gym10 | head -2; exit 1
