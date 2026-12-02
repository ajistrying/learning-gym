S=/home/learner/bin/grade.sh
[ -x $S ] || { echo "~/bin/grade.sh doesn't exist or isn't executable"; exit 1; }
for round in 1 2 3; do
  rm -f /srv/scores/*.txt
  for n in $(shuf -n $((3 + RANDOM % 6)) -e ana bruno carla diego elisa fabio gabi hugo ines joao kim leo); do
    echo $(( round == 3 ? 50 + RANDOM % 50 : RANDOM % 100 )) > /srv/scores/$n.txt
  done
  echo 50 > /srv/scores/zed.txt; echo 49 > /srv/scores/yuri.txt
  [ $round = 3 ] && rm /srv/scores/yuri.txt
  want=""; fails=0
  for f in /srv/scores/*.txt; do n=$(basename "$f" .txt)
    if [ "$(cat "$f")" -ge 50 ]; then want+="PASS $n"$'\n'; else want+="FAIL $n"$'\n'; fails=$((fails+1)); fi
  done
  chmod -R a+rX /srv/scores
  got=$(su - learner -c $S 2>/dev/null </dev/null); code=$?
  [ "$got" = "${want%$'\n'}" ] || { echo "output wrong for scores: $(grep -H . /srv/scores/*.txt | sed 's|/srv/scores/||' | tr '\n' ' ')"; exit 1; }
  [ $code = $fails ] || { echo "exit code was $code, expected $fails (number of FAILs)"; exit 1; }
done
