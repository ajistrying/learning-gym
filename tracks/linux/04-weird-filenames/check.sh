W=/home/learner/weird
for f in keep1.txt keep2.txt 'a b c' '-n' '--help' '[x]'; do
  [ -f "$W/$f" ] || { echo "'$f' was deleted or renamed; it must survive"; exit 1; }
done
[ -e "$W/*" ] && { echo "the file named '*' still exists"; exit 1; }
[ -e "$W/-rf" ] && { echo "the file named '-rf' still exists"; exit 1; }
[ -e "$W/my report.txt" ] && { echo "'my report.txt' still exists"; exit 1; }
cmp -s "$W/my_report.txt" /root/.gym/04.report || { echo "my_report.txt missing or its content changed"; exit 1; }
cmp -s /home/learner/help.txt /root/.gym/04.help || { echo "~/help.txt does not match the contents of '--help'"; exit 1; }
