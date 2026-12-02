mkdir -p ~/bin
cat > ~/bin/grade.sh <<'SCRIPT'
#!/bin/bash
fails=0
for f in /srv/scores/*.txt; do
  name=$(basename "$f" .txt)
  if [ "$(cat "$f")" -ge 50 ]; then echo "PASS $name"; else echo "FAIL $name"; fails=$((fails + 1)); fi
done
exit "$fails"
SCRIPT
chmod +x ~/bin/grade.sh
