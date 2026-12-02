tail -n +2 /srv/data/sales.csv | cut -d, -f2 | sort | uniq -c | sort -rn > ~/regions.txt
tail -n +2 /srv/data/sales.csv | cut -d, -f3 | sort -u > ~/products.txt
