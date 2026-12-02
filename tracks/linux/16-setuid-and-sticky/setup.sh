set -e
rm -rf /opt/tools /srv/dropbox /home/learner/suid.txt && mkdir -p /opt/tools/bin /opt/tools/libexec/helpers /srv/dropbox /root/.gym && chmod 700 /root/.gym
chmod 777 /srv/dropbox
names=(backup-helper netprobe mountctl logview reportgen pinger fsck-lite rotator sync-agent updater)
: > /root/.gym/16.expected
for n in "${names[@]}"; do
  d=/opt/tools/$([ $((RANDOM % 2)) = 0 ] && echo bin || echo libexec/helpers)
  cp /bin/true "$d/$n"
  case $((RANDOM % 4)) in
    0) chmod 4755 "$d/$n"; echo "$d/$n" >> /root/.gym/16.expected ;;
    1) chmod 2755 "$d/$n" ;;
    2) chmod 6755 "$d/$n"; echo "$d/$n" >> /root/.gym/16.expected ;;
    *) chmod 755 "$d/$n" ;;
  esac
done
cp /bin/true /opt/tools/bin/always-suid && chmod 4750 /opt/tools/bin/always-suid && echo /opt/tools/bin/always-suid >> /root/.gym/16.expected
sort -o /root/.gym/16.expected /root/.gym/16.expected
