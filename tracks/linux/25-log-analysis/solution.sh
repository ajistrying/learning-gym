L=/srv/logs/access.log
awk '{print $1}' $L | sort | uniq -c | sort -rn | head -n 5 > ~/top_ips
awk '$9 == 404 {print $7}' $L | sort -u > ~/not_found
awk -F'"' '$6 ~ /curl/' $L | wc -l > ~/curl_count
