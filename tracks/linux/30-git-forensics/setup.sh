set -e
H=/home/learner; rm -rf $H/repo $H/leaked_key && mkdir -p /root/.gym && chmod 700 /root/.gym
K=sk_live_$(head -c 32 /dev/urandom | md5sum | cut -c1-24); echo "$K" > /root/.gym/30.key
cat > /tmp/gym30.sh <<X
set -e
git config --global user.name "Learner"; git config --global user.email learner@penguin.local
git config --global init.defaultBranch main
git init -q -b main ~/repo && cd ~/repo
printf '# Shop\n\nWelcom to the project. Run make to build.\n' > README.md
printf 'API_KEY=changeme\nDEBUG=false\n' > .env.example
printf 'print("shop")\n' > app.py
git add . && git commit -qm "Initial commit"
printf 'API_KEY=$K\nDB_PASSWORD=hunter2\n' > secrets.env
git add secrets.env && git commit -qm "Add config for prod"
printf 'def total(items):\n    return sum(items)\n' > cart.py
git add cart.py && git commit -qm "Add cart"
git rm -q secrets.env && git commit -qm "Remove secrets (oops)"
printf 'print("shop v2")\n' > app.py && git commit -qam "Bump version"
X
su - learner -c 'bash /tmp/gym30.sh' </dev/null; rm -f /tmp/gym30.sh
git -C $H/repo -c safe.directory='*' rev-parse main > /root/.gym/30.main
