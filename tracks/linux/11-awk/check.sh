norm() { awk '{$1=$1; print}' "$1" 2>/dev/null; }
[ "$(norm /home/learner/rss_by_user)" = "$(cat /root/.gym/11.rss)" ] || { echo "~/rss_by_user is missing, has wrong sums, or isn't sorted largest-first"; exit 1; }
[ "$(norm /home/learner/hot)" = "$(cat /root/.gym/11.hot)" ] || { echo "~/hot should list commands with %CPU > 50 (strictly) in file order"; exit 1; }
