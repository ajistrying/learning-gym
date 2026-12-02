set -e
rm -rf /opt/gym /srv/env && mkdir -p /opt/gym/bin /srv/env
printf '#!/bin/sh\necho "hello from greet"\n' > /opt/gym/bin/greet && chmod 755 /opt/gym/bin/greet
head -c 32 /dev/urandom | md5sum | cut -c1-20 > /srv/env/token && chmod 644 /srv/env/token
sed -i -e '/opt\/gym\/bin/d' -e '/GYM_TOKEN/d' /home/learner/.bashrc
