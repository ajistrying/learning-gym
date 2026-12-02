H=/home/learner
[ -d $H/urgent ] || { echo "~/urgent does not exist"; exit 1; }
[ "$(ls -A $H/urgent | sort)" = "$(cat /root/.gym/12.expected)" ] || { echo "~/urgent should hold exactly the $(wc -l < /root/.gym/12.expected) URGENT messages"; exit 1; }
[ $(( $(ls -A $H/inbox | wc -l) + $(ls -A $H/urgent | wc -l) )) -eq 150 ] || { echo "some messages went missing (inbox + urgent should be 150)"; exit 1; }
