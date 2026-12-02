set -e
id alice >/dev/null 2>&1 || useradd -m alice
getent group devs >/dev/null && groupdel devs
rm -rf /srv/shared && mkdir -p /srv/shared && chmod 755 /srv/shared
sed -i '/^[[:space:]]*umask/d' /home/learner/.bashrc
