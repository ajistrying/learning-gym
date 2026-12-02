mkdir -p ~/unpack && cd ~/unpack
tar -xzf /srv/incoming/delivery.tar.gz
unzip -o -q payload/inner.zip
gunzip -f data.txt.gz
sed 's/^flag: //' data.txt > ~/flag
cd ~ && tar -czf docs.tar.gz --exclude='*.tmp' docs
