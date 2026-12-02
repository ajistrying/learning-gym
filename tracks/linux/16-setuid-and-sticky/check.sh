[ "$(cat /home/learner/suid.txt 2>/dev/null)" = "$(cat /root/.gym/16.expected)" ] || { echo "~/suid.txt should list exactly the setuid files, sorted ($(wc -l < /root/.gym/16.expected) of them)"; exit 1; }
[ "$(stat -c %a /srv/dropbox)" = 1777 ] || { echo "/srv/dropbox is $(stat -c %a /srv/dropbox), expected 1777"; exit 1; }
