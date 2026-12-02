[ "$(tr -d ' \n' < /home/learner/password 2>/dev/null)" = "$(cat /root/.gym/09.pw)" ] || { echo "~/password is missing or wrong (just the password, no sentence)"; exit 1; }
[ -f /home/learner/notes.txt ] || { echo "~/notes.txt does not exist"; exit 1; }
grep -q $'\r' /home/learner/notes.txt && { echo "~/notes.txt still contains carriage returns (\\r)"; exit 1; }
cmp -s /home/learner/notes.txt /root/.gym/09.notes || { echo "~/notes.txt content differs from the original (beyond line endings)"; exit 1; }
