# Code review: a security-sensitive PR

## The pull request

> **RPT-214: saved reports API (search, export download, saved filters, delete, key rotation)**
> (author: Marco, backend; second PR on this service)
>
> Moves the reports endpoints out of the old monolith into `reports/api.py`. Behaviour is meant to be
> the same as before:
>
> - Users only ever see their own org's reports. The product is multi-tenant: one bug here is a
>   cross-customer data leak.
> - `DELETE /reports/<id>` is **admin-only**, and only within the admin's org.
> - Export CSVs are written by a job to `/srv/reports/exports/<org_id>/`; users download them by name.
> - The UI remembers the user's last search filters in a `filters` cookie ("pickle keeps the types, so
>   dates round-trip without a schema").
> - Admins can rotate the org's API key used by the export integration.
>
> "Mostly a port. I added a `sort` parameter to search and the saved-filters cookie. Tested by hand
> against staging; the old endpoints had no tests either."

The whole of `pr.py` is new code in this repo; assume everything outside it (gateway, auth
middleware that sets `req.user`) works as described.

## How to review a security-sensitive change

Use the method from exercise 81 (description first, risk-first, correctness, design, nits), with a
security lens on the risk-first pass:

1. **List the trust boundaries.** What does the attacker control? Here: every `req.params` value,
   every header, every cookie. A logged-in user is still an attacker against *other* tenants.
2. **Follow each untrusted value from source to sink.** Sinks that matter: SQL text, filesystem
   paths, deserializers (`pickle`, `yaml.load`, `marshal`), shell commands, templates, redirects,
   logs. For each: is it parameterized, allow-listed, resolved-and-checked, or never used?
3. **Check authorization on every handler, not just authentication.** "Logged in" is not "allowed".
   Compare each handler's docstring promise ("admins only", "caller's org") with what the code checks.
   Some handlers here are fine; noticing which ones is part of the skill, and a good model to point to
   ("do it like `get_report`").
4. **Look at what leaves the system:** logs, error messages, timing.

Security findings that let one tenant read, change or destroy another tenant's data, or run code on
the server, are **blockers**. Leaking secrets into logs is at least **major**. Defence-in-depth gaps
that need another bug to matter are usually **minor**.

Write the exploit into the comment: `q = "x%' OR 1=1 --"` convinces faster than "possible SQLi".

## Your task

Fill `REVIEW` in `exercise.py` with `Comment(line, severity, note)` entries pointing at lines of
`pr.py`. `pr.py` has **8 planted issues: 4 blockers and 4 others**. Target 25 minutes.

Grading (same as all of this module): every blocker found at severity >= its planted one; 70% of the
others; at most 8 comments on lines with no planted issue; notes of 15+ characters. Misses are
reported by vague area. After you pass, compare your notes with the reference review (`solution.py`
in the track folder; the follow-up lists every issue).

## How this connects

Bug hunts 57-62 started from a symptom; security bugs usually have none until an attacker finds
them, which is why review is the main defence. The SQL track's parameterized queries are the fix for
the first blocker. Exercise 83 applies the same source-to-sink thinking to LLM prompts, where the
"sink" is the model and its tools.
