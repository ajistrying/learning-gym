sudo chmod +x /opt/shop/start.sh
sudo sed -i 's/^port=.*/port=8080/' /etc/shop/shop.conf
sudo truncate -s 0 /var/log/shop/shop.log
rogue=$(sudo ss -ltnpH 'sport = :8080' | grep -o 'pid=[0-9]*' | head -n1 | cut -d= -f2)
printf '%s\nport 8080 held by a stray cache warmup; log over quota; wrong port in config; start.sh not executable\n' "$rogue" > ~/incident.txt
sudo kill "$rogue"
for _ in $(seq 30); do sudo ss -ltnH 'sport = :8080' | grep -q . || break; sleep 0.2; done
sudo /opt/shop/start.sh
for _ in $(seq 30); do [ "$(curl -s http://127.0.0.1:8080/health)" = OK ] && break; sleep 0.2; done
