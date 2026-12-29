# AI Agent Watchdog Spec — overnight hold, fail visible

A small, tool-agnostic specification for AI-agent watchdogs: scheduled checks
that monitor your home, inbox, and systems, hold routine alerts overnight,
escalate what genuinely can't wait, and — critically — tell you when a check
itself has stopped working.

Born from a real household system run by someone who travels for work on
multi-day trips. Sanitized and generalized; bring your own stack.

**Start here, no signup:** run the [15-minute watchdog audit](CHECKLIST.md)
on one check you already have, then run the [30-second demo](#run-it-first-no-account-30-seconds).
If your system scores under 12/20, silence currently means “unknown,” not “fine.”

## The problem

Two failure modes kill trust in agent monitoring:

1. **Noise.** The agent wakes you at 3am to tell you everything is fine, or
   repeats the same alert every cycle until you mute it.
2. **Silence.** A check quietly breaks — expired token, dead sensor, stale
   data — and "no alerts" starts meaning "no monitoring." You find out weeks
   later.

A watchdog you can't trust either way is worse than none.

## The four rules

1. **Overnight hold.** Routine findings queue for the morning brief. Only
   genuinely urgent conditions break through during quiet hours.
2. **One alert per transition.** Alert when state *changes* (ok → warn,
   warn → urgent, urgent → recovered), never on every cycle while it stays
   the same.
3. **Fail visible.** Every check records when it last succeeded. A check that
   hasn't succeeded within its expected interval is itself an alert — in the
   brief, every day, until fixed. Silence is never success.
4. **Thresholds are hypotheses.** Every threshold ships with the reasoning
   behind it and gets revised against real data. A threshold nobody can
   explain is a future false alarm or a missed event.

## Example

**03:12 — routine, held.** A basement humidity sensor stops reporting.
State: `ok → degraded`. It's one sensor, no corroborating risk, nothing
changes before morning. The watchdog logs it, queues it for the brief, and
stays silent.

**03:40 — urgent, escalated.** Indoor temperature is falling fast toward
freezing while outdoor temperature is well below 0°C. State:
`ok → urgent`. This one can't wait for the brief — pipes don't care about
quiet hours. One alert, with the numbers and the trend.

**07:00 — morning brief excerpt:**

```text
MORNING BRIEF — Sun 07:00

OVERNIGHT
• Held overnight 03:12: humidity-sensor stopped reporting (last good value 41) (now unavailable).
• Also queued 05:00: humidity-sensor reading arrived stale (observed 03:00, received 05:00); state unknown, not ok, last success unchanged (still open).
• Escalated 03:40: indoor temp falling 1.8C/hr, now 6.2C; heating fault suspected

CHECKS
• OVERDUE: backup-job last succeeded 26h ago at 05:00 (expected every 24h). Silence is not success.
• FAILING: humidity-sensor last succeeded 9h ago at 21:45 (expected every 1h; >2x interval). Silence is not success.
• indoor-temp: urgent, last success 06:45.
```

Note the last block: the brief reports on the watchdogs themselves, not just
what they watch.

## Run it first (no account, 30 seconds)

Requires Python 3.9+ (standard library only).

```sh
git clone https://github.com/wyaaops/ai-agent-watchdog-spec.git
cd ai-agent-watchdog-spec
python3 demo/watchdog_demo.py
```

A dependency-free simulation of exactly that night: the 03:12 routine
failure held for the brief, the same failure repeated after a restart
without a second notice, the 03:40 urgent escalation sent once, stale,
malformed, boolean-valued and future-dated readings rejected (never ok),
a check past its interval labelled overdue and one past 2x its interval
labelled failing in the 07:00 brief.
Synthetic data only; see [`demo/README.md`](demo/README.md) for what it
does and does not prove.

## Quickstart

1. Pick **one** read-only check (a sensor, an inbox, a service status).
   Watchdogs report only — they never control a device.
2. Give it a state file (see
   [`templates/watchdog-state.example.json`](templates/watchdog-state.example.json)):
   current state, since when, last successful check, last alert sent.
3. Run it on a schedule. On each run: record the attempt, evaluate,
   compare to previous state, alert **only on transition**, and respect
   the overnight hold for routine severities. Advance `last_success_at`
   **only after a valid, fresh observation** — keep the observation time
   (`observed_at`) separately. A completed fetch can return yesterday's
   data: stale data is neither a success nor an all-clear. (A fresh
   dangerous reading *is* a successful check of an urgent condition.)
4. Render a morning brief from the state files (see
   [`templates/morning-brief.example.md`](templates/morning-brief.example.md)):
   what waited, what alerted, which checks are failing.
5. Read [`SPEC.md`](SPEC.md) before adding check #2. The escalation matrix
   and stale-data rules are where most home-grown versions go wrong.

## License

MIT — see [LICENSE](LICENSE). Use it, fork it, ship it.

---

*This spec is the free, open core of a larger build-it-yourself kit,
While You're Away — the full blueprint, templates, and failure lessons from
running this in a real household. Start with the free chapter:
[The Watchdog That Doesn't Wake You](https://gum.co/u/nunxhexd).*
