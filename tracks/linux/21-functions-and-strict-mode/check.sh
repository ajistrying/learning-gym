S=/home/learner/bin/backup.sh
[ -x $S ] || { echo "~/bin/backup.sh doesn't exist or isn't executable"; exit 1; }
grep -Eq '^[[:space:]]*set -euo pipefail' $S || { echo "the script should contain 'set -euo pipefail'"; exit 1; }
grep -Eq '(^|[[:space:]])(function[[:space:]]+usage|usage[[:space:]]*\(\))' $S || { echo "define a function named usage"; exit 1; }
T=$(mktemp -d /tmp/gym21-XXXX); chmod 755 $T; trap 'rm -rf $T' EXIT
run() { su learner -s /bin/bash -c "cd ~ && $S $*" >$T/out 2>$T/err </dev/null; }
run; c=$?
[ $c = 2 ] || { echo "with no arguments, exit code was $c (expected 2)"; exit 1; }
grep -qi usage $T/err || { echo "with no arguments, stderr should contain a usage line"; exit 1; }
[ -s $T/out ] && { echo "with no arguments, nothing should go to stdout"; exit 1; }
run a b c; [ $? = 2 ] || { echo "with three arguments, exit code should be 2"; exit 1; }
run /nonexistent/dir $T/dest; c=$?
[ $c = 1 ] || { echo "with a missing SRC directory, exit code was $c (expected 1)"; exit 1; }
[ -s $T/err ] || { echo "with a missing SRC, print an error to stderr"; exit 1; }
n=proj$RANDOM; mkdir -p $T/$n/sub; echo hi > $T/$n/a.txt; echo yo > $T/$n/sub/b.txt; chown -R learner $T
run $T/$n $T/out-dir/nested; c=$?
[ $c = 0 ] || { echo "valid run exited $c: $(head -c 300 $T/err)"; exit 1; }
[ "$(cat $T/out)" = "$T/out-dir/nested/$n.tar.gz" ] || { echo "stdout should be the archive path, got: $(head -c 200 $T/out)"; exit 1; }
l=$(tar -tzf $T/out-dir/nested/$n.tar.gz 2>/dev/null | sed 's|^\./||' | grep -v '/$' | sort | tr '\n' ' ')
[ "$l" = "$n/a.txt $n/sub/b.txt " ] || { echo "archive entries should be '$n/a.txt $n/sub/b.txt', got '$l'"; exit 1; }
