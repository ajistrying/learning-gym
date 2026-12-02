echo '127.0.0.1 intranet.gym' | sudo tee -a /etc/hosts > /dev/null
curl -s http://intranet.gym:8029/ > ~/intranet.txt
