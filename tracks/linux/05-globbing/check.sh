P=/home/learner/photos
[ -d "$P/batch1" ] || { echo "~/photos/batch1 does not exist"; exit 1; }
got=$(ls -A "$P/batch1" | sort)
[ "$got" = "$(cat /root/.gym/05.expected)" ] || { echo "batch1 does not contain exactly the right files ($(echo "$got" | grep -c .) there, $(wc -l < /root/.gym/05.expected) expected)"; exit 1; }
total=$(( $(find "$P" -type f | wc -l) ))
[ "$total" = "$(cat /root/.gym/05.total)" ] || { echo "some files were deleted (count changed)"; exit 1; }
