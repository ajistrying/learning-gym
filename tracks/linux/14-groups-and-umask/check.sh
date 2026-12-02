getent group devs >/dev/null || { echo "group devs does not exist"; exit 1; }
for u in learner alice; do id -nG $u | tr ' ' '\n' | grep -qx devs || { echo "$u is not a member of devs"; exit 1; }; done
[ "$(stat -c '%G %a' /srv/shared)" = "devs 2775" ] || { echo "/srv/shared is '$(stat -c '%G %a' /srv/shared)', expected 'devs 2775'"; exit 1; }
u=$(su - learner -c 'bash -ic umask' 2>/dev/null </dev/null | tail -n1)
[ "$u" = "0002" ] || { echo "a new interactive shell for learner has umask $u, expected 0002"; exit 1; }
