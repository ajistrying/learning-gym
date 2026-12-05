# Bug hunt: webhooks going to the wrong integration

## The bug report
> **INT-219 (P1): Slack never gets order notifications; CRM gets everything twice**
>
> Integrations are configured in one dict, `{integration: [event types]}`, and loaded at start-up with
> `router.load_integrations(config, send)`.
>
> - The Slack channel has received nothing since the deploy, yet the delivery dashboard says every
>   `order.created` was "delivered to slack and crm".
> - The CRM team reports duplicate `order.created` calls, plus calls for event types it never subscribed
>   to (`order.paid` showed up labelled as `order.created`).
> - Separately, ops says the dispatcher worker "ignores Ctrl-C" when a handler is mid-delivery and has to
>   be `kill -9`'d during deploys. A handler that calls `sys.exit()` doesn't stop it either.
>
> **Repro:**
> ```python
> from exercise import WebhookRouter
> calls = []
> router = WebhookRouter()
> router.load_integrations({"slack": ["order.created"], "crm": ["order.created"]},
>                          lambda *args: calls.append(args))
> router.dispatch("order.created", {"id": 1})
> calls   # expected [('slack', 'order.created', {...}), ('crm', 'order.created', {...})]
> ```
>
> **Expected:** each integration's handler forwards only its own events, named correctly. A handler that
> raises an ordinary error is logged and reported as failed while the others still run, but a shutdown
> request (`KeyboardInterrupt`, `SystemExit`) propagates and stops dispatching.

## Your task
Fix `exercise.py` so `test_exercise.py` passes, with the smallest change you can explain. Keep the
public API (a test checks `load_integrations`'s parameters). Two tests already pass; keep them passing.

Interview tip: the dashboard lied ("delivered to slack") because the report and the actual call
use different sources of truth. Say that out loud when you find it. It is the kind of observation
that interviewers score.
