(crontab -l; echo '15 3 * * * /home/learner/bin/rotate.sh'; echo '*/10 * * * 1-5 /home/learner/bin/ping.sh') | crontab -
