base64 -d /srv/msg/secret.txt | tr 'A-Za-z' 'N-ZA-Mn-za-m' | awk '{print $NF}' > ~/password
tr -d '\r' < /srv/msg/notes.txt > ~/notes.txt
