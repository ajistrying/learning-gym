H=/home/learner; G=/root/.gym
cmp -s $H/out.txt $G/07.out || { echo "~/out.txt should contain exactly noisy's stdout"; exit 1; }
cmp -s $H/err.txt $G/07.err || { echo "~/err.txt should contain exactly noisy's stderr"; exit 1; }
[ "$(sort $H/both.txt 2>/dev/null)" = "$(sort $G/07.out $G/07.err)" ] || { echo "~/both.txt should contain both streams (all 12 lines)"; exit 1; }
[ "$(tr -d ' \n' < $H/exit.txt 2>/dev/null)" = "$(cat $G/07.code)" ] || { echo "~/exit.txt is missing or not noisy's exit status"; exit 1; }
