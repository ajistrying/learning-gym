set -e
rm -rf /srv/api /home/learner/admins.txt /home/learner/by_country.json && mkdir -p /srv/api /root/.gym && chmod 700 /root/.gym
python3 - <<'X'
import json, random
first = "ana bruno carla diego elisa fabio gabi hugo ines joao kim leo maria nuno olga paulo rita sara tiago vera".split()
users = []
for i in range(45):
    n = random.choice(first)
    users.append({"id": 1000 + i, "name": n.title(), "email": f"{n}.{i}@example.com",
                  "role": random.choice(["admin", "dev", "dev", "viewer", "viewer"]),
                  "active": random.random() < 0.7, "country": random.choice(["BR", "PT", "US", "DE", "JP", "IN"]),
                  "logins": random.randint(0, 500)})
users[0].update(role="admin", active=True); users[1].update(role="admin", active=False)
json.dump(users, open("/srv/api/users.json", "w"), indent=2)
admins = sorted(u["email"] for u in users if u["active"] and u["role"] == "admin")
open("/root/.gym/31.admins", "w").write("\n".join(admins) + "\n")
counts = {}
for u in users: counts[u["country"]] = counts.get(u["country"], 0) + 1
json.dump(counts, open("/root/.gym/31.countries", "w"))
X
chmod -R a+rX /srv/api
