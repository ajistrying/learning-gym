norm() { awk '{$1=$1; print}' "$1" 2>/dev/null; }
[ "$(norm /home/learner/regions.txt)" = "$(cat /root/.gym/08.regions)" ] || { echo "~/regions.txt is missing, has wrong counts, or isn't sorted most-first"; exit 1; }
[ "$(norm /home/learner/products.txt)" = "$(cat /root/.gym/08.products)" ] || { echo "~/products.txt should list each product once, alphabetically (no header)"; exit 1; }
