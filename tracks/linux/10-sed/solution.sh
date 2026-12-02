n=$(cat ~/new_port)
sed -i -e "s/^port = .*/port = $n/" -e 's/^debug/# &/' -e '/^[[:space:]]*$/d' -e 's/0\.0\.0\.0/127.0.0.1/g' ~/app.conf
