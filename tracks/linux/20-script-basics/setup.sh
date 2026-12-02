set -e
rm -rf /srv/scores /home/learner/bin/grade.sh && mkdir -p /srv/scores /home/learner/bin
chown learner:learner /home/learner/bin
for n in ana bruno carla diego elisa fabio; do echo $((RANDOM % 100)) > /srv/scores/$n.txt; done
chmod -R a+rX /srv/scores
