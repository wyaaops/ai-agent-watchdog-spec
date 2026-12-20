# Morning Brief — example

Rendered from watchdog state files. One decision at a time; detail behind
the headline, never the other way around.

---

**Needs a decision (1)**

1. Inbox triage has been failing for 31h (expected every 6h). Inbox
   coverage is absent until fixed. Likely an expired token — re-auth when
   you have two minutes.

**Overnight**

- Held 03:12 — humidity sensor offline, last good reading 41% (stale).
  No corroborating risk. Check battery when home.
- Escalated 03:40 — indoor temperature falling 1.8°C/hr toward freezing.
  Acknowledged 03:44. Recovered 05:20, now stable at 19.5°C.

**Checks**

- 14 of 15 checks succeeded in the last 24h.
- Failing: `inbox-triage` (last success 31h ago), `basement-humidity`
  (last success 03:12, sensor offline).
- All other checks within freshness budget.

**Quiet otherwise.** Nothing else crossed a threshold overnight.

---

Format rules:

- Lead with the one decision that has a clock. Everything else queues.
- Held items show timestamps and data age; stale values are labelled stale.
- The checks section always runs, even when everything is green — that is
  how "no news" stays trustworthy.
- No credentials, account numbers, or occupancy detail in the brief.
