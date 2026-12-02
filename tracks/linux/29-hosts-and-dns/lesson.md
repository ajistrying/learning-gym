# Name resolution: /etc/hosts and DNS

**Why.** "It works with the IP but not with the name" and "staging is pointing at prod" are both
name-resolution bugs. Knowing the lookup order saves hours.

**First principles**
- Programs turn names into addresses through the C library. It follows `/etc/nsswitch.conf`,
  usually `hosts: files dns`: first **`/etc/hosts`**, then the DNS servers in `/etc/resolv.conf`.
- `/etc/hosts` is a plain table: `IP  name [aliases...]`, one per line. Great for local overrides
  and testing a new server before DNS changes.
- `getent hosts NAME` resolves exactly like your programs do (hosts file included).
  `dig NAME` / `dig +short NAME` ask DNS directly, useful but they **ignore /etc/hosts**.
- `/etc/hosts` is root-owned. `sudo echo '...' >> /etc/hosts` fails, because the `>>` is done by
  your own unprivileged shell before sudo even runs. Use:
  `echo '127.0.0.1 name' | sudo tee -a /etc/hosts`
  (`tee -a` appends, and *it* runs as root).
- In containers `/etc/hosts` is managed by Docker: edit it in place (append), don't replace it.
- HTTP servers often host many sites on one IP and choose by the **Host** header, which curl fills
  from the URL's name. That's why a name can work where the bare IP doesn't.

## Mission
A web server on port 8029 of this machine only answers requests addressed to the name
`intranet.gym`, which nothing resolves yet.

1. Make `intranet.gym` resolve to `127.0.0.1` **system-wide** (so `getent hosts intranet.gym` works).
2. Fetch `http://intranet.gym:8029/` and save the response body to `~/intranet.txt`.
