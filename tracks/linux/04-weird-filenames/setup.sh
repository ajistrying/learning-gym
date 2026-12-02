set -e
W=/home/learner/weird
rm -rf "$W" /home/learner/help.txt && mkdir -p "$W" /root/.gym && chmod 700 /root/.gym
rnd() { head -c 32 /dev/urandom | md5sum | cut -c1-12; }
cd "$W"
for f in keep1.txt keep2.txt 'a b c' '-n' 'my report.txt' '*' '-rf' '--help' '[x]'; do echo "$(rnd)" > "./$f"; done
cp -- '--help' /root/.gym/04.help
cp -- 'my report.txt' /root/.gym/04.report
chown -R learner:learner "$W"
