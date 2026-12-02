set -e
H=/home/learner; rm -rf /srv/incoming $H/unpack $H/flag $H/docs $H/docs.tar.gz
mkdir -p /srv/incoming /root/.gym && chmod 700 /root/.gym
F=$(head -c 32 /dev/urandom | md5sum | cut -c1-16); echo "$F" > /root/.gym/18.flag
t=$(mktemp -d); cd $t
echo "flag: $F" > data.txt && gzip data.txt
zip -qj inner.zip data.txt.gz && mkdir payload && mv inner.zip payload/
echo "nothing here" > payload/README
tar -czf /srv/incoming/delivery.tar.gz payload; cd /; rm -rf $t
chmod -R a+rX /srv/incoming
mkdir -p $H/docs/guides $H/docs/drafts
for f in intro.md guides/setup.md guides/faq.md drafts/idea.txt; do echo "$f $RANDOM" > $H/docs/$f; done
for f in cache.tmp guides/old.tmp drafts/~scratch.tmp; do echo junk > $H/docs/$f; done
(cd $H && find docs -type f ! -name '*.tmp' | sort) > /root/.gym/18.files
chown -R learner:learner $H/docs
