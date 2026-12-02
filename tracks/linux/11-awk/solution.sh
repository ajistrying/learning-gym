awk 'NR>1 { s[$1] += $5 } END { for (u in s) print u, s[u] }' /srv/data/ps.txt | sort -k2,2nr > ~/rss_by_user
awk 'NR>1 && $3 > 50 { print $6 }' /srv/data/ps.txt > ~/hot
