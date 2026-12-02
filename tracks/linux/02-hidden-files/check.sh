[ -f /home/learner/token ] || { echo "~/token does not exist yet"; exit 1; }
[ "$(tr -d ' \n' < /home/learner/token)" = "$(cat /root/.gym/02.token)" ] || { echo "~/token holds the wrong value (decoy? or included 'TOKEN='?)"; exit 1; }
