[ -f /home/learner/errors ] || { echo "~/errors does not exist yet"; exit 1; }
got=$(wc -l < /home/learner/errors); want=$(wc -l < /root/.gym/06.expected)
cmp -s /home/learner/errors /root/.gym/06.expected || { echo "~/errors has $got lines, expected $want (or same count but wrong lines/order)"; exit 1; }
