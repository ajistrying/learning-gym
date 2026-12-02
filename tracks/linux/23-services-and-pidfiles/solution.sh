nohup /usr/local/bin/tickd >> ~/tickd.log 2>&1 &
echo $! > ~/tickd.pid
sleep 1.5
