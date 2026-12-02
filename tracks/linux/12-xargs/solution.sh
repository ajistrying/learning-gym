mkdir -p ~/urgent
grep -lZ URGENT ~/inbox/* | xargs -0 mv -t ~/urgent
