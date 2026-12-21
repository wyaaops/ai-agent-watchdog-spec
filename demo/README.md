# Demo — one synthetic night, no account needed

Requires Python 3.9+ (standard library only).

```sh
git clone https://github.com/wyaaops/ai-agent-watchdog-spec.git
cd ai-agent-watchdog-spec
python3 demo/watchdog_demo.py
```
No signup, no network, no API key, no
real device. It replays fixture readings through the rules in
[`../SPEC.md`](../SPEC.md) and prints what a watchdog following them
would do:

| Time | Fixture | Result |
|---|---|---|
| 03:12 | Humidity sensor stops reporting | Routine → **held** for the morning brief |
| 03:20 / 03:25 | Same failure again, then again after a simulated restart (state reloaded from disk, shown in output) | **No second notice** (one alert per transition, restart-safe) |
| 03:40 | Indoor temp falling fast toward freezing | Urgent → **escalated immediately**, once |
| 05:00 | Reading observed 03:00 but only received at 05:00 (arrived stale) | **Unavailable**, not ok — stale data is not a successful check; last success stays 21:45 |
| 06:30 | Malformed reading (`"banana"`) | Rejected; last good value keeps its old timestamp |
| 06:45 | Temp still urgent | Fresh success recorded, **no re-escalation** |
| 07:00 | Morning brief renders from state | Held items, the escalation, an **overdue** backup check (26h on a 24h interval — overdue, not yet failing) and a **failing** humidity check (9h on a 1h interval, >2x) |

Expected output:

```text
ONE SYNTHETIC NIGHT (quiet hours 21:30-07:00)

03:12  routine, held for the brief: humidity-sensor stopped reporting (last good value 41)
03:20  same humidity-sensor failure again: no second notice (already degraded)
03:25  simulated restart: state reloaded from disk
03:25  same failure after restart: still no second notice (restart-safe)
03:40  URGENT, escalated now: indoor temp falling 1.8C/hr, now 6.2C; heating fault suspected
05:00  routine, held for the brief: humidity-sensor reading arrived stale (observed 03:00, received 05:00); state unknown, not ok, last success unchanged
06:30  malformed humidity-sensor reading rejected (already unavailable, no new notice)

MORNING BRIEF — Sun 07:00

OVERNIGHT
• Held overnight 03:12: humidity-sensor stopped reporting (last good value 41) (now unavailable).
• Also queued 05:00: humidity-sensor reading arrived stale (observed 03:00, received 05:00); state unknown, not ok, last success unchanged (still open).
• Escalated 03:40: indoor temp falling 1.8C/hr, now 6.2C; heating fault suspected

CHECKS
• OVERDUE: backup-job last succeeded 26h ago at 05:00 (expected every 24h). Silence is not success.
• FAILING: humidity-sensor last succeeded 9h ago at 21:45 (expected every 1h; >2x interval). Silence is not success.
• indoor-temp: urgent, last success 06:45.

State written to demo/watchdog-state.json
Self-checks passed: held once per transition, urgent sent once, stale/malformed/boolean/future never became ok, daytime degraded queued, overdue vs failing labelled separately.
```

Validation rejects boolean, non-finite, malformed-timestamp and
future-dated readings without advancing `last_success_at` (built-in
probes assert this). A daytime `degraded` transition queues for the
brief rather than sending immediately, per the SPEC matrix.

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
