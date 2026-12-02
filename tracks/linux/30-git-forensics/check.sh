g() { git -C /home/learner/repo -c safe.directory='*' "$@"; }
[ "$(tr -d ' \n' < /home/learner/leaked_key 2>/dev/null)" = "$(cat /root/.gym/30.key)" ] || { echo "~/leaked_key is missing or wrong (the value from the deleted secrets.env)"; exit 1; }
g rev-parse -q --verify refs/heads/fix-readme >/dev/null || { echo "branch fix-readme does not exist"; exit 1; }
[ "$(g rev-parse main)" = "$(cat /root/.gym/30.main)" ] || { echo "main was changed; commit on fix-readme only"; exit 1; }
[ "$(g rev-parse fix-readme)" != "$(g rev-parse main)" ] || { echo "fix-readme has no new commit yet"; exit 1; }
g merge-base --is-ancestor main fix-readme || { echo "fix-readme should start from main"; exit 1; }
r=$(g show fix-readme:README.md)
echo "$r" | grep -q 'Welcome to the project' && ! echo "$r" | grep -q 'Welcom ' || { echo "README.md on fix-readme still has the typo"; exit 1; }
[ -z "$(g status --porcelain)" ] || { echo "working tree is not clean (uncommitted changes)"; exit 1; }
