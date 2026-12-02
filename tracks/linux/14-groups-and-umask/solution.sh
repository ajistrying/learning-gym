sudo groupadd devs
sudo usermod -aG devs learner
sudo usermod -aG devs alice
sudo chgrp devs /srv/shared
sudo chmod 2775 /srv/shared
echo 'umask 002' >> ~/.bashrc
