set -e
H=/home/learner; rm -rf $H/inbox $H/urgent && mkdir -p $H/inbox /root/.gym && chmod 700 /root/.gym
: > /root/.gym/12.expected
senders=(bob alice "carol smith" ops "the boss" hr)
for i in $(seq -w 1 150); do
  f="msg $i from ${senders[RANDOM % 6]}.txt"
  r=$((RANDOM % 10))
  if [ $r -lt 2 ]; then body="URGENT: please look at ticket $RANDOM"; echo "$f" >> /root/.gym/12.expected
  elif [ $r -lt 4 ]; then body="not urgent, whenever you have time"
  else body="fyi: report $RANDOM attached"; fi
  printf 'From: x\nSubject: %s\n\n%s\n' "$i" "$body" > "$H/inbox/$f"
done
sort -o /root/.gym/12.expected /root/.gym/12.expected
chown -R learner:learner $H/inbox
