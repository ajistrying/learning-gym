"""Reference review of pr.py (saved-reports handlers)."""
from review import Comment

REVIEW: list[Comment] = [
    Comment(57, "blocker",
            "SQL injection: `q` goes into the SQL text via an f-string. q = \"x%' OR 1=1 --\" returns "
            "every org's reports (and SQLite allows worse). `sort` is allow-listed, good; do the same for "
            "data with parameters: \"... WHERE org_id = ? AND title LIKE ? ORDER BY \" + sort, "
            "(user.org_id, f\"%{q}%\"). Add a test with a quote in q."),
    Comment(77, "blocker",
            "Path traversal: `name` comes from the URL and is joined unchecked. name='../12/payroll.csv' "
            "reads another org's export, and an absolute name ('/etc/passwd') replaces the whole path "
            "because Path / '/abs' discards the left side. Resolve and check containment: "
            "base = (EXPORT_DIR / str(org)).resolve(); p = (base / name).resolve(); "
            "if not p.is_relative_to(base): 404. Better still, look exports up by id in the DB."),
    Comment(89, "blocker",
            "Unsafe deserialization: pickle.loads on a cookie the client controls is remote code "
            "execution (a crafted pickle runs any callable on load). Store filters as JSON "
            "(json.dumps/json.loads with a schema check) or keep them server-side; if the client must "
            "hold state, sign it (hmac) and still never unpickle it."),
    Comment(99, "blocker",
            "Missing authorization: the docstring says admins only and same org, but the code only checks "
            "that someone is logged in. Any user can delete any org's report by id (IDOR). Check "
            "user.is_admin and add `AND org_id = ?` to the DELETE (return 404 if rowcount == 0), like "
            "get_report does. Add tests for non-admin and other-org deletes."),
    Comment(54, "major",
            "Logs every request header, which includes Authorization and Cookie (session tokens) in plain "
            "text in the log pipeline. Log an allow-list of fields (user id, query length) or redact "
            "sensitive headers; OWASP logging guidance says never log session ids or tokens."),
    Comment(113, "major",
            "Writes the new API key to the logs, so anyone with log access can call the export "
            "integration. Log that a rotation happened (who, when, maybe a key fingerprint), never the "
            "key. Related: the key is stored in plain text; store a hash and compare against that."),
    Comment(81, "minor",
            "The error body echoes the absolute server path and the OS error to the client, which helps "
            "an attacker map the filesystem (and confirms traversal attempts). Return a generic "
            "'not found' and log the detail server-side."),
    Comment(119, "minor",
            "`==` on secrets leaks timing information about how many leading characters match. Use "
            "hmac.compare_digest(given.encode(), expected.encode())."),
]
