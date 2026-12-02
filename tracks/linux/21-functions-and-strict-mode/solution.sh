mkdir -p ~/bin
cat > ~/bin/backup.sh <<'SCRIPT'
#!/bin/bash
set -euo pipefail

usage() { echo "usage: $0 SRC DEST" >&2; }

[ $# -eq 2 ] || { usage; exit 2; }
src=$1 dest=$2
[ -d "$src" ] || { echo "error: $src is not a directory" >&2; exit 1; }
mkdir -p "$dest"
name=$(basename "$src")
tar -czf "$dest/$name.tar.gz" -C "$(dirname "$src")" "$name"
echo "$dest/$name.tar.gz"
SCRIPT
chmod +x ~/bin/backup.sh
