set -e
P=/home/learner/project; rm -rf $P && mkdir -p $P/secrets $P/public /root/.gym && chmod 700 /root/.gym
cd $P
printf '#!/bin/bash\necho deploying\n' > deploy.sh; echo "db: prod" > config.yml
echo "-----BEGIN KEY-----" > secrets/key.pem; echo "<h1>hi</h1>" > public/index.html; echo "todo" > notes.txt
chown -R learner:learner $P
chmod 644 deploy.sh; chmod 666 config.yml secrets/key.pem; chmod 777 secrets; chmod 700 public; chmod 600 public/index.html
modes=(777 775 757 577 677); m=${modes[RANDOM % 5]}; chmod $m notes.txt
# remove x for all, w for group+other
echo $m | awk '{u=substr($1,1,1); g=substr($1,2,1); o=substr($1,3,1); printf "%d%d%d\n", and(u,6), and(g,4), and(o,4)}' > /root/.gym/13.notes
