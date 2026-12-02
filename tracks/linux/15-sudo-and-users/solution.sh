sudo useradd -m -s /bin/bash -G adm deploy
echo 'deploy ALL=(root) NOPASSWD: /usr/bin/tail' | sudo tee /etc/sudoers.d/deploy >/dev/null
sudo chmod 440 /etc/sudoers.d/deploy
