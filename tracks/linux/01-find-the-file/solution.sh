cp "$(find /srv/archive -type f -size +1M -user alice 2>/dev/null)" ~/found
