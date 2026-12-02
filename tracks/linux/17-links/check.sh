H=/home/learner
[ -L $H/current ] || { echo "~/current is not a symlink"; exit 1; }
[ "$(readlink -f $H/current)" = "$H/releases/$(cat /root/.gym/17.newest)" ] || { echo "~/current points to $(readlink $H/current), which is not the newest version"; exit 1; }
[ -f $H/backup/data.db ] && [ ! -L $H/backup/data.db ] || { echo "~/backup/data.db missing (or it's a symlink, not a hard link)"; exit 1; }
[ "$(stat -c %i $H/data.db)" = "$(stat -c %i $H/backup/data.db)" ] || { echo "~/backup/data.db is a separate file (different inode), not a hard link"; exit 1; }
