e=$(getent passwd deploy) || { echo "user deploy does not exist"; exit 1; }
[ "$(echo "$e" | cut -d: -f6)" = /home/deploy ] || { echo "deploy's home should be /home/deploy"; exit 1; }
[ "$(stat -c %U /home/deploy 2>/dev/null)" = deploy ] || { echo "/home/deploy doesn't exist or isn't owned by deploy (useradd -m)"; exit 1; }
[ "$(echo "$e" | cut -d: -f7)" = /bin/bash ] || { echo "deploy's shell should be /bin/bash"; exit 1; }
id -nG deploy | tr ' ' '\n' | grep -qx adm || { echo "deploy is not in group adm"; exit 1; }
[ -f /etc/sudoers.d/deploy ] || { echo "/etc/sudoers.d/deploy does not exist"; exit 1; }
visudo -cf /etc/sudoers.d/deploy >/dev/null 2>&1 || { echo "/etc/sudoers.d/deploy has a syntax error (visudo -cf)"; exit 1; }
sudo -l -U deploy /usr/bin/tail >/dev/null 2>&1 || { echo "deploy cannot run /usr/bin/tail via sudo"; exit 1; }
sudo -l -U deploy | grep -q 'NOPASSWD' || { echo "the rule should not ask for a password (NOPASSWD)"; exit 1; }
for c in /bin/bash /usr/bin/cat /usr/bin/ls /usr/bin/vi; do
  sudo -l -U deploy $c >/dev/null 2>&1 && { echo "deploy can run $c as root: too much privilege"; exit 1; }
done; exit 0
