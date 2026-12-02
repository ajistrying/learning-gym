curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8028/api/hello > ~/status
curl -s -X POST -H 'X-Agent: gym' -H 'Content-Type: application/json' -d '{"user": "learner"}' \
  http://127.0.0.1:8028/api/token | jq -r .token > ~/token
