# Talk HTTP with curl

**Why.** Every service you'll debug speaks HTTP. curl lets you see the raw exchange (status, headers,
body) without a browser hiding things from you.

**First principles**
- An HTTP request is a **method** (`GET`, `POST`...), a **path**, **headers** (`Name: value`), and
  optionally a **body**. The response is a **status code**, headers, and a body.
- Status classes: `2xx` ok, `3xx` redirect (see the `Location` header), `4xx` you did something
  wrong (`400` bad request, `403` forbidden, `404` not found), `5xx` server broke.

**curl essentials**
- `curl -s URL` body only, silent progress. `-i` include response headers. `-v` show everything,
  request included (best for debugging).
- `-L` follow redirects. `-o file` save body; `-o /dev/null -w '%{http_code}'` print only the status.
- `-H 'Name: value'` add a header. `-X POST` set the method.
- `-d '{"a":1}'` send a body (implies POST); add `-H 'Content-Type: application/json'` for JSON.
- Pipe JSON into `jq -r .field` to extract a value without quotes.

## Mission
A small API runs on `http://127.0.0.1:8028/`. Start at `/` and follow its directions.

1. `~/status`: the HTTP status code that `GET /api/hello` returns **when you don't follow redirects**
   (just the number).
2. `~/token`: the token the API gives you at the end of the trail (just the token string, no JSON,
   no quotes).
