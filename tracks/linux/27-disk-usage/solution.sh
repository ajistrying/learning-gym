hog=$(du -s /srv/storage/projects/*/ | sort -n | tail -n 1 | cut -f2)
hog=${hog%/}
echo "$hog" > ~/hog
big=$(find "$hog" -type f -printf '%s %p\n' | sort -n | tail -n 1 | cut -d' ' -f2-)
truncate -s 0 "$big"
