f=$(find /srv/vault -type f -name '.*' -path '*/.*/*')
cut -d= -f2 "$f" > ~/token
