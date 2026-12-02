[ "$(sed 's|/*$||' /home/learner/hog 2>/dev/null | tr -d ' ')" = "$(cat /root/.gym/27.hog)" ] || { echo "~/hog is missing or not the biggest project (measure bytes with du, not file counts)"; exit 1; }
f=$(cat /root/.gym/27.file)
[ -f "$f" ] || { echo "the largest file was deleted: empty it instead (a process may hold it open)"; exit 1; }
[ "$(stat -c %s "$f")" = 0 ] || { echo "the largest file in that project is not empty yet"; exit 1; }
[ "$(find /srv/storage/projects -type f | wc -l)" = "$(cat /root/.gym/27.count)" ] || { echo "files were deleted; only empty the one file"; exit 1; }
[ "$(stat -c %s /srv/storage/projects/*/assets/big.tar)" = 3000000 ] || { echo "you emptied a file in the wrong project"; exit 1; }
