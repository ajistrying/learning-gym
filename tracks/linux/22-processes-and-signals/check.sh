alive() { ps -eo stat=,comm= | awk -v n="$1" '$2 == n && $1 !~ /^Z/' | grep -q .; }
alive hog && { echo "hog is still running"; exit 1; }
alive stubborn && { echo "stubborn is still running (it ignores SIGTERM...)"; exit 1; }
alive reloader || { echo "reloader is not running any more; it should have survived (rerun 'gym reset' to restart it)"; exit 1; }
grep -q reloaded /tmp/reloader.log 2>/dev/null || { echo "reloader hasn't received SIGHUP yet (no entry in /tmp/reloader.log)"; exit 1; }
