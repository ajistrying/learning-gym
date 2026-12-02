set -e
B=/srv/storage/projects; rm -rf /srv/storage /home/learner/hog && mkdir -p $B /root/.gym && chmod 700 /root/.gym
names=($(shuf -e alpha beta gamma delta epsilon zeta))
for n in "${names[@]}"; do
  mkdir -p $B/$n/src $B/$n/assets
  for i in $(seq 1 20); do head -c $((RANDOM * 8)) /dev/zero > $B/$n/src/file$i.dat; done
done
hog=${names[0]}; many=${names[1]}
deep=$B/$hog/build/cache/$(head -c 8 /dev/urandom | md5sum | cut -c1-6)
mkdir -p $deep && head -c 16000000 /dev/zero > $deep/debug.log
head -c 1500000 /dev/zero > $B/$hog/assets/video.mp4
mkdir -p $B/$many/node_modules
for i in $(seq 1 300); do head -c 20000 /dev/zero > $B/$many/node_modules/pkg$i.js; done
head -c 3000000 /dev/zero > $B/$many/assets/big.tar
echo $B/$hog > /root/.gym/27.hog; echo $deep/debug.log > /root/.gym/27.file
find $B -type f | wc -l > /root/.gym/27.count
chown -R learner:learner /srv/storage
