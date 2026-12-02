[ "$(cat /home/learner/admins.txt 2>/dev/null)" = "$(cat /root/.gym/31.admins)" ] || { echo "~/admins.txt should list active admins' emails, sorted, no quotes"; exit 1; }
got=$(jq -S . /home/learner/by_country.json 2>/dev/null) || { echo "~/by_country.json is missing or not valid JSON"; exit 1; }
[ "$got" = "$(jq -S . /root/.gym/31.countries)" ] || { echo "~/by_country.json has the wrong counts or shape (want an object like {\"BR\": 7})"; exit 1; }
