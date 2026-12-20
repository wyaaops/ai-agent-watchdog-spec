# Watchdog Specification

Tool-agnostic. Implement it with cron + scripts, an agent framework, or a
home-automation platform — the rules are the product, not the runtime.

## 1. Concepts

- **Check** — one scheduled, read-only evaluation of one thing (sensor,
  inbox, service, account balance, backup freshness…).
- **State** — the check's current verdict, persisted between runs.
- **Transition** — a change of state. The only thing that may alert.
- **Brief** — a periodic (usually morning) digest rendered from state files:
  what waited, what alerted, which checks are failing.
- **Quiet hours** — a configured window (e.g. 21:30–07:00 local) during
  which routine alerts are held for the brief.

## 2. States

| State      | Meaning                                             | Default handling        |
|------------|-----------------------------------------------------|-------------------------|
| `ok`       | Within thresholds, data fresh                       | Silent                  |
| `degraded` | Partial data or soft threshold crossed              | Queue for brief         |
| `warn`     | Threshold crossed, not time-critical                | Queue for brief         |
| `urgent`   | Time-critical; waiting causes harm or loss          | Alert immediately       |
| `failing`  | The check itself cannot complete or data is stale   | Brief, daily, until fixed |
| `unknown`  | Never ran, or state file missing/corrupt            | Treat as `failing`      |

Rules:

- `failing` and `unknown` are never silent. They appear in every brief until
  resolved. A monitoring gap you know about is manageable; one you don't is
  the incident.
- Recovery is a transition too: `urgent → ok` sends one "recovered" note
  (held for the brief if it happens during quiet hours and the original
  alert was already acknowledged).

## 3. Escalation matrix

| Transition              | Quiet hours | Outside quiet hours |
|-------------------------|-------------|---------------------|
| `ok → degraded`         | Hold        | Brief               |
| `ok → warn`             | Hold        | Alert once          |
| `warn → urgent`         | **Alert**   | Alert               |
| `ok → urgent`           | **Alert**   | Alert               |
| `* → failing`           | Hold*       | Brief               |
| `urgent → ok` (recovery)| Hold        | Alert once          |
| No transition           | Silent      | Silent              |

\* Unless the failing check is the *only* coverage for an urgent-class risk
(e.g. freeze protection). Then its failure is itself urgent.

Escalation is about **time-to-harm**, not scariness. Ask: "If nobody acts
until morning, is the outcome materially worse?" If no, it waits — however
dramatic it looks at 3am.

## 4. Overnight hold

- Configure quiet hours in local time, with an explicit timezone. Anchor to
  the household's timezone, not the traveller's phone.
- Held items are **queued, not dropped**: they appear in the next brief with
  timestamps.
- The hold applies to notifications, never to recording. State files update
  around the clock.
- Non-urgent watchdog *failures* during quiet hours are held and logged the
  same way — the brief is where they surface.

## 5. Transition-only alerting

- Persist previous state; compare before notifying.
- One alert per transition. Re-alerting on a steady state trains the human
  to ignore you.
- Optional reminder: if `urgent` remains unacknowledged after a configured
  interval, re-alert once with "still urgent, unacknowledged." Never loop.
- Every alert carries: what changed, current value, threshold, trend if
  known, and since when. "Something is wrong" is not an alert.

## 6. Heartbeat / last-success

Every check records, on every completed run:

- `last_run_at` — when it last executed
- `last_success_at` — when it last completed *and* got fresh data
- `expected_interval` — how often it should succeed

A check is `failing` when `now - last_success_at > 2 × expected_interval`
(tune per check). The brief lists every failing check with its last-success
age. This is the single most important rule in this spec: **absence of
alerts must never be indistinguishable from absence of monitoring.**

## 7. Stale-data handling

- Data carries its own timestamp; a successful fetch of old data is not a
  successful check.
- If the newest data point is older than the check's freshness budget, the
  state is `degraded` at best, `failing` if beyond 2× budget.
- Never present a stale value as current. Briefs show the age: "41% (as of
  03:12, sensor offline since)".
- Flatlined values (identical readings across many cycles) are a staleness
  signal, not reassurance. Check that readings actually vary.

## 8. Thresholds as hypotheses

- Every threshold is documented with: value, reasoning, date set, and what
  evidence would change it.
- Review thresholds against briefs monthly. False alarms and near-misses are
  data.
- Prefer rates and corroboration over single absolute values where possible
  (temperature *falling fast* + below-freezing outside beats a lone low
  reading).

## 9. Security rules

- **Report only.** Watchdogs never control a device, send mail, move money,
  or change configuration. Observation and notification only. Actuation, if
  it exists at all, lives behind separate, explicit human approval.
- **Least privilege.** Read-only credentials, scoped per check. A watchdog
  that can read one sensor should not hold keys to the house.
- **Narrow bridges.** If a local core and a cloud layer both exist, define
  exactly what crosses between them. Default: summaries out, nothing in.
- **Sanitize briefs.** Briefs name conditions, not credentials, account
  numbers, or precise occupancy patterns. Assume the brief channel can leak.
- **Fail visible, never silent** — including security failures. An auth
  error is a `failing` check in the brief, not a quiet retry loop.

## 10. State file

One JSON file per check (see
[`templates/watchdog-state.example.json`](templates/watchdog-state.example.json)).
Plain files are the source of truth; dashboards and briefs are renders.
If the state file is missing or corrupt, the check is `unknown` → `failing`.

## 11. Conformance checklist

- [ ] Alerts only on transition
- [ ] Quiet-hours hold for routine severities; urgent breaks through
- [ ] `last_success_at` tracked; failing checks in every brief
- [ ] Stale data labelled with age, never shown as current
- [ ] Thresholds documented with reasoning
- [ ] Read-only credentials; report-only behaviour
- [ ] Brief shows: what waited, what alerted, which checks are failing
