set -e
id deploy >/dev/null 2>&1 && userdel -r deploy 2>/dev/null || true
id deploy >/dev/null 2>&1 && userdel deploy
rm -rf /home/deploy /etc/sudoers.d/deploy
