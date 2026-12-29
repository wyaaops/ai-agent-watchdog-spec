# The 15-minute watchdog audit

A free, no-signup checklist. Use it on any scheduled check, cron job, home sensor, backup, or AI-agent task. If you cannot answer a line, that line is your next fix.

## 1. Prove it ran
- [ ] Every check records `last_attempt_at` separately from `last_success_at`.
- [ ] `last_success_at` advances only after a fresh, valid observation — not after a fetch that returned stale, malformed, or future-dated data.
- [ ] The observation time (`observed_at`) is stored separately from the fetch time.
- [ ] A check past its expected interval is labelled overdue; past 2×, failing. Silence is never success.

## 2. Alert once, on transition
- [ ] State is stored (`previous_state`, `state_since`) between runs.
- [ ] You are notified when state changes — worse, recovered, or a different failure — not every cycle it stays broken.
- [ ] Recovery sends one closing message, so flapping checks become visible over time.
- [ ] Restarting the checker does not re-send an already-reported alert.

## 3. Decide what may wake you
- [ ] The urgent list is short, written down, and every entry passes: “waiting until morning changes the outcome.”
- [ ] Non-urgent findings during quiet hours are held with a timestamp, not dropped.
- [ ] Held items surface in the morning brief, including ones that recovered overnight.
- [ ] Severity is decided by deterministic rules; an AI model may phrase the summary but never downgrade severity.

## 4. Make the brief judge absence
- [ ] Coverage comes first: “13 of 15 checks healthy; 14 succeeded in the last 24 hours.”
- [ ] Stale/missing checks are named explicitly, with last success and expected interval.
- [ ] Durations are shown (“failing since 03:12”), not just states.
- [ ] State lives in plain files you can read, diff, and back up. The brief/dashboard is only a render.

## 5. Write the reasoning down
- [ ] Every threshold carries why it was set and when.
- [ ] Watchdogs are read-only: they report, they never control a device or move money.
- [ ] No secrets, credentials, account numbers, or occupancy schedules in state files or briefs.
- [ ] You have broken one check on purpose and watched the system report it.

**Scoring:** 18–20, trustworthy. 12–17, usable with known gaps. Under 12, silence currently means “unknown,” not “fine.”

Run the 30-second simulation in [`demo/`](demo/) to see the overnight-hold, dedup, stale-data, and overdue rules working together.

---
*Disclosure: this checklist is the free core of [While You're Away](https://gum.co/u/nunxhexd), a build-it-yourself kit with the full blueprint, templates, setup checklist, and failure post-mortems. The sampler chapter is free; the checklist above needs no signup either way.*
