[ -f /home/learner/line ] || { echo "~/line does not exist yet"; exit 1; }
[ "$(cat /home/learner/line)" = "$(cat /root/.gym/03.line)" ] || { echo "~/line is not the requested line (off by one?)"; exit 1; }
[ "$(tr -d ' \n' < /home/learner/count 2>/dev/null)" = "$(cat /root/.gym/03.count)" ] || { echo "~/count is missing or wrong (just the number, please)"; exit 1; }
