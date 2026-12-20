# Demo — one synthetic night, no account needed

```sh
python3 watchdog_demo.py
```

Python 3 standard library only. No signup, no network, no API key, no
real device. It replays fixture readings through the rules in
[`../SPEC.md`](../SPEC.md) and prints what a watchdog following them
would do:

| Time | Fixture | Result |
|---|---|---|
| 03:12 | Humidity sensor stops reporting | Routine → **held** for the morning brief |
| 03:20 / 03:25 | Same failure again, incl. after a simulated restart | **No second notice** (one alert per transition, restart-safe) |
| 03:40 | Indoor temp falling fast toward freezing | Urgent → **escalated immediately**, once |
| 05:00 | Reading fetched fine but observed 2h ago | **Unavailable**, not ok — stale data is not a successful check |
| 06:30 | Malformed reading (`"banana"`) | Rejected; last good value keeps its old timestamp |
| 06:45 | Temp still urgent | Fresh success recorded, **no re-escalation** |
| 07:00 | Morning brief renders from state | Held items, the escalation, and an **overdue** backup check that quietly stopped succeeding 26h ago |

State is written to `watchdog-state.json` beside the script (atomic
replace, one writer) so you can inspect exactly what was persisted.
Delete it and re-run — output is deterministic. The script ends with
self-checks and exits non-zero if a rule regresses.

## What this does not prove

- **Whole-host failure.** If the machine running checks dies, it cannot
  report its own silence. The brief shows last-success age when something
  can still read it; remote coverage needs an independent observer.
- **Delivery.** "Escalated" here means a notification was *requested*
  and logged. Real notifiers can time out after accepting a message —
  that outcome is *unknown*, not sent, and must be reconciled rather
  than blindly retried. This demo does not promise exactly-once delivery.
- **Latency.** Urgent bypasses quiet hours *after detection*. Scheduler
  cadence, source freshness, and the delivery service bound the rest.
- **Safety.** Synthetic data, report-only, never controls a device.
  Not an alarm service; keep certified alarms independent.

Escalation here is plain rules, no AI model. A model may optionally
summarize validated facts into nicer prose — it never decides severity.
