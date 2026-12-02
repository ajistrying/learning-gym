set -e
rm -f /home/learner/{out,err,both,exit}.txt && mkdir -p /root/.gym && chmod 700 /root/.gym
S=$(head -c 32 /dev/urandom | md5sum | cut -c1-8); C=$((2 + RANDOM % 120))
cat > /usr/local/bin/noisy <<NOISY
#!/bin/bash
for i in 1 2 3 4 5 6; do
  echo "out \$i $S"
  echo "err \$i $S: something went sideways" >&2
done
exit $C
NOISY
chmod 755 /usr/local/bin/noisy
/usr/local/bin/noisy > /root/.gym/07.out 2> /root/.gym/07.err || true
echo $C > /root/.gym/07.code
