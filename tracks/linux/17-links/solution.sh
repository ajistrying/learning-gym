ln -sfn ~/releases/"$(ls ~/releases | sort -V | tail -n 1)" ~/current
ln ~/data.db ~/backup/data.db
