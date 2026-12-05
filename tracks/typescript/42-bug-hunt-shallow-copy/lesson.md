# Bug hunt: undo that doesn't undo

**Bug report #6044, "Undo is broken on the notifications page, and new users get someone else's settings"**

> On the settings page, **Undo** works for the theme toggle, and for un-muting a channel. But:
>
> 1. Turn email notifications off, press Undo: the toggle stays off. The undo stack *does* shrink.
> 2. Mute `#random`, then `#memes`, press Undo: both are still muted.
> 3. Scariest one, from staging: after QA user Alice muted `#random` and turned push off, every user who signed up
>    afterwards (same server process) started with `#random` muted and push notifications off.
>    Restarting the server "fixes" it.
>
> Every change *does* create a new settings object (we checked: `store.current !== previous`), so
> we don't understand how history gets changed.

**Repro**

```ts
const store = new SettingsStore()
store.setNotification("email", false)
store.undo()
store.current.notifications.email   // false; expected true

const alice = new SettingsStore()
alice.muteChannel("random")
new SettingsStore().current.mutedChannels   // ["random"]; expected []
```

**Expected**

- `undo()` restores the settings exactly as they were before the last change, for every kind of
  change.
- A store's changes never affect `DEFAULT_SETTINGS`, other stores, or the store's own history.

## Your task

Fix `exercise.ts` without changing the public API. Two tests already pass: keep them passing.
Before you edit, draw (on paper or in a comment) which objects the history entries point to after
two changes.
