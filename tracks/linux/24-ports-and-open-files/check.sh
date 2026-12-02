[ "$(tr -d ' \n' < /home/learner/answer 2>/dev/null)" = "$(cat /root/.gym/24.answer)" ] || { echo "~/answer is missing or isn't the body served on the 20000-29999 port"; exit 1; }
[ "$(tr -d ' \n' < /home/learner/holder 2>/dev/null)" = "$(cat /root/.gym/24.db.pid)" ] || { echo "~/holder is missing or isn't the PID holding /srv/locks/db.lock"; exit 1; }
