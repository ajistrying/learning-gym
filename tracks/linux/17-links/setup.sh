set -e
H=/home/learner; rm -rf $H/releases $H/current $H/backup $H/data.db && mkdir -p $H/releases $H/backup /root/.gym && chmod 700 /root/.gym
minors=(9 $((10 + RANDOM % 6)) $(shuf -i 2-8 -n 3))
for m in "${minors[@]}"; do mkdir -p "$H/releases/1.$m.$((RANDOM % 12))"; done
# make the alphabetically-last one the newest by mtime, as a decoy
touch -d '2001-01-01' $H/releases/*; touch "$H/releases/$(ls $H/releases | sort | tail -1)"
ls $H/releases | sort -V | tail -1 > /root/.gym/17.newest
head -c 4096 /dev/urandom > $H/data.db
chown -R learner:learner $H/releases $H/backup $H/data.db
