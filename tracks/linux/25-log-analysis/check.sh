H=/home/learner; G=/root/.gym
norm() { awk '{$1=$1; print}' "$1" 2>/dev/null; }
[ "$(norm $H/top_ips)" = "$(cat $G/25.top)" ] || { echo "~/top_ips should be the 5 busiest IPs as '<count> <ip>', busiest first"; exit 1; }
[ "$(norm $H/not_found)" = "$(cat $G/25.404)" ] || { echo "~/not_found should list each 404 path once, sorted"; exit 1; }
[ "$(tr -d ' \n' < $H/curl_count 2>/dev/null)" = "$(cat $G/25.curl)" ] || { echo "~/curl_count is wrong (count by user-agent field, not anywhere in the line)"; exit 1; }
