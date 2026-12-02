set -e
rm -rf /srv/data /home/learner/regions.txt /home/learner/products.txt
mkdir -p /srv/data /root/.gym && chmod 700 /root/.gym
regions=(north south east west central islands)
products=(widget gadget gizmo doohickey sprocket thingamajig whatsit)
counts=($(shuf -i 8-90 -n 6))
: > /root/.gym/08.regions; tmp=$(mktemp)
for i in "${!regions[@]}"; do
  r=${regions[i]}; c=${counts[i]}
  echo "$c $r" >> /root/.gym/08.regions
  for _ in $(seq "$c"); do
    echo "2024-0$((1 + RANDOM % 9))-$((10 + RANDOM % 18)),$r,${products[RANDOM % 6]},$((RANDOM % 500)).$((RANDOM % 100))" >> "$tmp"
  done
done
{ echo "date,region,product,amount"; shuf "$tmp"; } > /srv/data/sales.csv; rm "$tmp"
sort -rn -o /root/.gym/08.regions /root/.gym/08.regions
tail -n +2 /srv/data/sales.csv | cut -d, -f3 | sort -u > /root/.gym/08.products
chmod -R a+rX /srv/data
