set -e
P=/home/learner/photos
rm -rf "$P" && mkdir -p "$P" /root/.gym && chmod 700 /root/.gym
: > /root/.gym/05.expected
for n in $(shuf -i 1-399 -n 220); do
  num=$(printf %04d "$n")
  exts=(jpg JPG png jpeg jpg.bak jpg JPG)
  e=${exts[RANDOM % ${#exts[@]}]}
  f="IMG_$num.$e"; touch "$P/$f"
  [ "$n" -ge 100 ] && [ "$n" -le 199 ] && { [ "$e" = jpg ] || [ "$e" = JPG ]; } && echo "$f" >> /root/.gym/05.expected
done
touch "$P/img_0150.jpg" "$P/IMG_01.jpg" "$P/IMG_0150x.jpg" "$P/IMG_1150.jpg"
ls "$P" | wc -l > /root/.gym/05.total
sort -o /root/.gym/05.expected /root/.gym/05.expected
chown -R learner:learner "$P"
