set -e
H=/home/learner; mkdir -p $H/bin
for s in rotate ping hello; do printf '#!/bin/sh\necho "%s ran at $(date)" >> /tmp/%s.log\n' $s $s > $H/bin/$s.sh; done
chmod 755 $H/bin/*.sh; chown -R learner:learner $H/bin
printf '# my jobs\n@reboot /home/learner/bin/hello.sh\n' > /tmp/gym26.cron
crontab -u learner /tmp/gym26.cron && rm /tmp/gym26.cron
