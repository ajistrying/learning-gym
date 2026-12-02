# Sandbox for the Linux track. Throwaway: `docker rm -f gym-linux` resets everything.
FROM debian:stable-slim
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      bash-completion ca-certificates coreutils cron curl dnsutils file findutils gawk git grep \
      iproute2 iputils-ping jq less lsof man-db nano netcat-openbsd procps psmisc python3 sed \
      sudo tar tree unzip util-linux vim-tiny wget xz-utils zip \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m -s /bin/bash learner \
    && echo 'learner ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/learner \
    && echo 'PS1="\[\e[1;32m\]\u@\h\[\e[0m\]:\[\e[1;34m\]\w\[\e[0m\]\$ "' >> /home/learner/.bashrc
WORKDIR /home/learner
