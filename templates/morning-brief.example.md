# Morning Brief — example

Suggested format, illustrative times and synthetic data. Rendered from
watchdog state files. One decision at a time is an editorial aim, not a
response-time promise; detail behind the headline, never the other way
around.

---

**Wed 14 Jan 2026 · 07:00**

**Needs a decision (1)**

1. Inbox check last succeeded 31 hours ago (expected every 6h). Treat
   coverage as absent. Check the error before assuming an expired login.

**Overnight**

- Held: humidity last measured 41% at 02:42 (stale, 4h 18m old). First
  missed reading 03:12 → degraded. At 04:12, 90 minutes without success
  → failing. Last attempt 06:42. Current humidity unknown. No
  corroborating risk.
- Escalated 03:40 — indoor temperature falling 1.8°C/hr toward freezing.
  Acknowledged 03:44. Recovered 05:20, now stable at 19.5°C.
  (Separate illustrative scenario; requested, delivered and acknowledged
  are distinct outcomes in a live system.)

**Checks**

- 13 of 15 checks healthy now; 14 succeeded at least once in the last
  24 hours. (The two counts measure different windows.)
- Currently failing: `inbox-triage` (last success 31h ago),
  `basement-humidity` (failing since 04:12; last success 02:42).
- All other checks within freshness budget.

**Quiet otherwise.** Nothing else crossed a threshold overnight.

---

Format rules:

- Lead with the one decision that has a clock. Everything else queues.
- Held items show timestamps and data age; stale values are labelled stale
  with their observation time, never shown as current.
- Show resolutions too, and track which brief included each event, so a
  recovery is neither dropped nor repeated in the next brief.
- The checks section always runs, even when everything is green — that is
  how "no news" stays trustworthy. Compare against the expected-check
  list; silence alone cannot certify coverage.
- No credentials, account numbers, or occupancy detail in the brief.
