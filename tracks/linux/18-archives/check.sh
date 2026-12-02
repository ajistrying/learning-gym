H=/home/learner
[ "$(tr -d ' \n' < $H/flag 2>/dev/null)" = "$(cat /root/.gym/18.flag)" ] || { echo "~/flag is missing or wrong (just the value after 'flag: ')"; exit 1; }
[ -f $H/docs.tar.gz ] || { echo "~/docs.tar.gz does not exist"; exit 1; }
l=$(tar -tzf $H/docs.tar.gz 2>/dev/null) || { echo "~/docs.tar.gz is not a gzip-compressed tar"; exit 1; }
l=$(echo "$l" | sed 's|^\./||' | grep -v '/$' | sort)
echo "$l" | grep -q '\.tmp$' && { echo "the archive still contains .tmp files"; exit 1; }
[ "$l" = "$(cat /root/.gym/18.files)" ] || { echo "archive entries should be exactly: $(cat /root/.gym/18.files | tr '\n' ' ')"; exit 1; }
