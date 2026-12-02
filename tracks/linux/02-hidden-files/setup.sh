set -e
rm -rf /srv/vault /home/learner/token && mkdir -p /root/.gym && chmod 700 /root/.gym
rnd() { head -c 32 /dev/urandom | md5sum | cut -c1-16; }
V=/srv/vault
mkdir -p $V/docs/drafts $V/.config/.old $V/archive/.trash $V/tmp/.cache $V/projects/site
echo "TOKEN=$(rnd)" > $V/docs/.draft            # hidden file, visible dir
echo "TOKEN=$(rnd)" > $V/.notes                  # hidden file at top level
echo "TOKEN=$(rnd)" > $V/archive/.trash/readme   # visible file in hidden dir
echo "TOKEN=$(rnd)" > $V/projects/site/token.txt
echo "nothing to see here" > $V/docs/readme.txt
echo "keep looking" > $V/tmp/.cache/index
T=$(rnd); echo "$T" > /root/.gym/02.token
dirs=(.config/.old archive/.trash tmp/.cache)
names=(.k .session .ring)
d=${dirs[RANDOM % 3]}; n=${names[RANDOM % 3]}
echo "TOKEN=$T" > "$V/$d/$n"
chmod -R a+rX $V
