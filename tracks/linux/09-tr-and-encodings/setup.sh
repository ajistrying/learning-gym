set -e
rm -rf /srv/msg /home/learner/password /home/learner/notes.txt && mkdir -p /srv/msg /root/.gym && chmod 700 /root/.gym
P=$(head -c 32 /dev/urandom | md5sum | cut -c1-14); echo "$P" > /root/.gym/09.pw
echo "Well done, agent. The vault password is $P" | tr 'A-Za-z' 'N-ZA-Mn-za-m' | base64 > /srv/msg/secret.txt
for i in $(seq 1 12); do echo "note $i: $(head -c 16 /dev/urandom | md5sum | cut -c1-20)"; done > /root/.gym/09.notes
sed 's/$/\r/' /root/.gym/09.notes > /srv/msg/notes.txt
chmod -R a+rX /srv/msg
