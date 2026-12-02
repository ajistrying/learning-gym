set -e
id alice >/dev/null 2>&1 || useradd -m alice
id bob   >/dev/null 2>&1 || useradd -m bob
rm -rf /srv/archive /home/learner/found && mkdir -p /srv/archive/{2023,2024/q1,2024/q2,misc}
for i in $(seq 1 30); do head -c $((RANDOM % 4000)) /dev/urandom > /srv/archive/misc/f$i.dat; done
head -c 3000000 /dev/urandom > /srv/archive/2023/backup.tar     # big but bob's
head -c 2500000 /dev/urandom > /srv/archive/2024/q2/.cache.bin  # the one: big + alice
head -c 900000  /dev/urandom > /srv/archive/2024/q1/notes.bin   # alice but small
chown -R bob /srv/archive && chown alice /srv/archive/2024/q2/.cache.bin /srv/archive/2024/q1/notes.bin
chmod -R a+rX /srv/archive
