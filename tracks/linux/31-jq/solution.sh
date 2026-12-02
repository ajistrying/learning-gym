jq -r '.[] | select(.active and .role == "admin") | .email' /srv/api/users.json | sort > ~/admins.txt
jq 'group_by(.country) | map({key: .[0].country, value: length}) | from_entries' /srv/api/users.json > ~/by_country.json
