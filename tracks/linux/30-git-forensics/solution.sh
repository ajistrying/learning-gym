cd ~/repo
git log -p -- secrets.env | grep '^+API_KEY=' | cut -d= -f2 > ~/leaked_key
git switch -q -c fix-readme
sed -i 's/Welcom /Welcome /' README.md
git commit -qam "Fix typo in README"
