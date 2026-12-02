tab=$(crontab -u learner -l 2>/dev/null | grep -Ev '^[[:space:]]*(#|$)')
[ -n "$tab" ] || { echo "learner's crontab is empty"; exit 1; }
echo "$tab" | grep -Eq '^@reboot[[:space:]]+/home/learner/bin/hello\.sh' || { echo "the existing @reboot entry was lost: keep it"; exit 1; }
echo "$tab" | awk '$6 == "/home/learner/bin/rotate.sh" && $1 + 0 == 15 && $1 ~ /^[0-9]+$/ && $2 ~ /^0?3$/ && $3 == "*" && $4 == "*" && ($5 == "*" || $5 == "0-6" || $5 == "0-7")' | grep -q . \
  || { echo "no line runs /home/learner/bin/rotate.sh daily at 03:15"; exit 1; }
echo "$tab" | awk '$6 == "/home/learner/bin/ping.sh" && ($1 == "*/10" || $1 == "0-59/10" || $1 == "0,10,20,30,40,50") && $2 == "*" && $3 == "*" && $4 == "*" && tolower($5) ~ /^(1-5|mon-fri|1,2,3,4,5)$/' | grep -q . \
  || { echo "no line runs /home/learner/bin/ping.sh every 10 minutes on weekdays"; exit 1; }
