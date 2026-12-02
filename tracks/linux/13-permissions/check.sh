P=/home/learner/project
want() { [ "$(stat -c %a "$P/$1" 2>/dev/null)" = "$2" ] || { echo "$1 is $(stat -c %a "$P/$1" 2>/dev/null), expected $2"; exit 1; }; }
want deploy.sh 750; want config.yml 640; want secrets 700; want secrets/key.pem 600
want public 755; want public/index.html 644; want notes.txt "$(cat /root/.gym/13.notes)"
