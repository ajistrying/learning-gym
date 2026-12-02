find /opt/tools -type f -perm -4000 | sort > ~/suid.txt
sudo chmod 1777 /srv/dropbox
