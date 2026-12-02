out=$(su - learner -c 'bash -ic "type -P greet; printenv GYM_TOKEN; type -P ls"' 2>/dev/null </dev/null)
[ "$(echo "$out" | sed -n 1p)" = /opt/gym/bin/greet ] || { echo "in a new interactive shell, greet is not found in /opt/gym/bin"; exit 1; }
[ "$(echo "$out" | sed -n 2p)" = "$(cat /srv/env/token)" ] || { echo "GYM_TOKEN is not exported with the token value in a new interactive shell"; exit 1; }
[ "$(echo "$out" | sed -n 3p)" = /usr/bin/ls ] || { echo "ls is no longer found: you replaced PATH instead of extending it"; exit 1; }
