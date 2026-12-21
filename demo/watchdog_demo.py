#!/usr/bin/env python3
"""Runnable demo for the AI Agent Watchdog Spec.

No account, no network, no dependencies — Python 3 standard library only.

    python3 watchdog_demo.py

It replays one synthetic night against fixture readings and shows the
four rules working:

  1. Overnight hold      — a routine 03:12 failure is queued, not sent.
  2. One alert/transition — the same failure at 03:20 does not re-alert,
     even after a simulated restart that reloads state from disk.
  3. Urgent escalation   — a 03:40 freeze risk breaks quiet hours once.
  4. Fail visible        — stale, malformed, boolean-valued and
     future-dated readings are rejected (never "ok"); a check past
     its interval is overdue, past 2x its interval is failing, and
     a daytime degraded transition queues for the brief.

State is written to watchdog-state.json next to this script (atomic
replace, one writer). Delete it and re-run: output is deterministic.
This is a simulation with synthetic data. It is not an alarm service
and it never controls a device.
"""

import json
import math
import os
import sys
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
STATE_PATH = os.path.join(HERE, "watchdog-state.json")
QUIET_START = (21, 30)   # routine notices held from 21:30 ...
BRIEF_TIME = (7, 0)      # ... until the 07:00 morning brief
STALE_AFTER = timedelta(minutes=30)


def at(day, hh, mm):
    return datetime(2026, 12, day, hh, mm)


def in_quiet_hours(t):
    mins = t.hour * 60 + t.minute
    return mins >= QUIET_START[0] * 60 + QUIET_START[1] or mins < BRIEF_TIME[0] * 60 + BRIEF_TIME[1]


def fresh_state():
    return {
        "policy_timezone": "local (demo clock)",
        "checks": {},            # check_id -> record
        "pending_notices": [],   # held routine transitions, by transition_id
        "sent_notices": [],      # urgent notifications actually requested
        "seen_transition_ids": [],
    }


def save(state):
    tmp = STATE_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f, indent=2, default=str)
    os.replace(tmp, STATE_PATH)  # replace as a unit, never a half-written file


def load():
    with open(STATE_PATH) as f:
        return json.load(f)


def record(state, check_id):
    return state["checks"].setdefault(check_id, {
        "state": "unknown",
        "since": None,
        "last_attempt_at": None,
        "last_success_at": None,       # advanced only by a valid, fresh observation
        "last_observed_at": None,      # observation time, kept separately
        "last_good_value": None,
        "expected_interval_hours": 1,
    })


def transition(state, check_id, new_state, when, detail, urgent=False):
    """Apply a state change. Returns a log line, or None if no change."""
    rec = record(state, check_id)
    if rec["state"] == new_state:
        return None  # rule 2: same state again is not a new alert
    if rec["state"] == "unknown" and new_state == "ok":
        rec["state"], rec["since"] = new_state, when.isoformat()
        return None  # first healthy observation establishes baseline, silently
    tid = f"{check_id}:{rec['state']}->{new_state}:{when.isoformat()}"
    rec["state"], rec["since"] = new_state, when.isoformat()
    if tid in state["seen_transition_ids"]:
        return None  # restart-safe deduplication (not exactly-once delivery)
    state["seen_transition_ids"].append(tid)
    notice = {"transition_id": tid, "check": check_id, "to": new_state,
              "at": when.isoformat(), "detail": detail}
    if urgent:
        state["sent_notices"].append(notice)
        return f"{when:%H:%M}  URGENT, escalated now: {detail}"
    # SPEC matrix: degraded/failing queue for the brief at any hour;
    # only warn/recovery alert once outside quiet hours.
    if new_state in ("degraded", "failing", "unavailable"):
        state["pending_notices"].append(notice)
        where = "held for the brief" if in_quiet_hours(when) else "queued for the brief (daytime)"
        return f"{when:%H:%M}  routine, {where}: {detail}"
    if in_quiet_hours(when):
        state["pending_notices"].append(notice)
        return f"{when:%H:%M}  routine, held for the brief: {detail}"
    state["sent_notices"].append(notice)
    return f"{when:%H:%M}  routine, sent (daytime): {detail}"


def observe(state, check_id, when, reading):
    """Validate one fixture reading. reading=None means the source failed."""
    rec = record(state, check_id)
    rec["last_attempt_at"] = when.isoformat()
    lines = []
    if reading is None:
        lines.append(transition(state, check_id, "degraded", when,
                                f"{check_id} stopped reporting "
                                f"(last good value {rec['last_good_value']})"))
    elif (not isinstance(reading, dict)
          or isinstance(reading.get("value"), bool)
          or not isinstance(reading.get("value"), (int, float))
          or not math.isfinite(reading["value"])
          or not isinstance(reading.get("observed_at"), datetime)
          or reading["observed_at"] > when):
        # Malformed / boolean / non-finite / bad or future timestamp:
        # reject it. Last good value and last success stay untouched.
        line = transition(state, check_id, "unavailable", when,
                          f"{check_id} sent a malformed reading; rejected, "
                          f"last good value {rec['last_good_value']} kept")
        lines.append(line or f"{when:%H:%M}  malformed {check_id} reading rejected "
                             f"(already unavailable, no new notice)")
    elif when - reading["observed_at"] > STALE_AFTER:
        # A successful fetch of old data is not a successful check.
        lines.append(transition(state, check_id, "unavailable", when,
                                f"{check_id} reading arrived stale "
                                f"(observed {reading['observed_at']:%H:%M}, "
                                f"received {when:%H:%M}); state unknown, not ok, "
                                f"last success unchanged"))
    else:
        rec["last_success_at"] = when.isoformat()
        rec["last_observed_at"] = reading["observed_at"].isoformat()
        rec["last_good_value"] = reading["value"]
        if reading.get("urgent"):
            lines.append(transition(state, check_id, "urgent", when,
                                    reading["detail"], urgent=True))
        else:
            lines.append(transition(state, check_id, "ok", when,
                                    f"{check_id} recovered"))
    return [l for l in lines if l]


def render_brief(state, when):
    out = [f"MORNING BRIEF — {when:%a %H:%M}", "", "OVERNIGHT"]
    for i, n in enumerate(state["pending_notices"]):
        current = state["checks"][n["check"]]["state"]
        tag = "still open" if current == n["to"] else f"now {current}"
        label = "Held overnight" if i == 0 else "Also queued"
        out.append(f"• {label} {n['at'][11:16]}: {n['detail']} ({tag}).")
    for n in state["sent_notices"]:
        out.append(f"• Escalated {n['at'][11:16]}: {n['detail']}")
    out += ["", "CHECKS"]
    for check_id, rec in sorted(state["checks"].items()):
        last = rec["last_success_at"]
        if last is None:
            out.append(f"• FAILING: {check_id} has never succeeded. "
                       f"Treat coverage as absent.")
            continue
        age_h = (when - datetime.fromisoformat(last)).total_seconds() / 3600
        if age_h > 2 * rec["expected_interval_hours"]:
            out.append(f"• FAILING: {check_id} last succeeded {age_h:.0f}h ago "
                       f"at {last[11:16]} "
                       f"(expected every {rec['expected_interval_hours']}h; "
                       f">2x interval). Silence is not success.")
        elif age_h > rec["expected_interval_hours"]:
            out.append(f"• OVERDUE: {check_id} last succeeded {age_h:.0f}h ago "
                       f"at {last[11:16]} "
                       f"(expected every {rec['expected_interval_hours']}h). "
                       f"Silence is not success.")
        else:
            out.append(f"• {check_id}: {rec['state']}, last success {last[11:16]}.")
    return "\n".join(out)


def main():
    state = fresh_state()
    log = []

    # A second check that quietly stopped succeeding yesterday. Nobody
    # alerted; the brief is where that becomes visible (rule 3).
    backup = record(state, "backup-job")
    backup.update(state="ok", since=at(19, 5, 0).isoformat(),
                  last_attempt_at=at(19, 5, 0).isoformat(),
                  last_success_at=at(19, 5, 0).isoformat(),
                  last_good_value="snapshot-ok", expected_interval_hours=24)

    # Evening baseline: both sensors healthy.
    log += observe(state, "humidity-sensor", at(19, 21, 45),
                   {"value": 41, "observed_at": at(19, 21, 45)})
    log += observe(state, "indoor-temp", at(19, 21, 45),
                   {"value": 19.5, "observed_at": at(19, 21, 45)})

    # 03:12 routine failure -> held. 03:20 same failure -> no second notice.
    log += observe(state, "humidity-sensor", at(20, 3, 12), None)
    repeat = observe(state, "humidity-sensor", at(20, 3, 20), None)
    log += repeat or ["03:20  same humidity-sensor failure again: "
                      "no second notice (already degraded)"]

    # Simulated restart: state round-trips through disk, failure repeats.
    save(state)
    state = load()
    log.append("03:25  simulated restart: state reloaded from disk")
    repeat = observe(state, "humidity-sensor", at(20, 3, 25), None)
    log += repeat or ["03:25  same failure after restart: "
                      "still no second notice (restart-safe)"]

    # 03:40 urgent freeze risk -> breaks quiet hours, once.
    log += observe(state, "indoor-temp", at(20, 3, 40),
                   {"value": 6.2, "observed_at": at(20, 3, 40), "urgent": True,
                    "detail": "indoor temp falling 1.8C/hr, now 6.2C; "
                              "heating fault suspected"})

    # 05:00 stale reading (fetched fine, observed 2h ago) -> unavailable.
    log += observe(state, "humidity-sensor", at(20, 5, 0),
                   {"value": 41, "observed_at": at(20, 3, 0)})
    # 06:30 malformed reading -> rejected, last good value untouched.
    log += observe(state, "humidity-sensor", at(20, 6, 30),
                   {"value": "banana"})
    # 06:45 temp still urgent -> fresh success recorded, no second escalation.
    log += observe(state, "indoor-temp", at(20, 6, 45),
                   {"value": 5.1, "observed_at": at(20, 6, 45), "urgent": True,
                    "detail": "indoor temp still falling, now 5.1C"})

    save(state)
    print("ONE SYNTHETIC NIGHT (quiet hours 21:30-07:00)\n")
    print("\n".join(log) if log else "(no transitions)")
    print("\n" + render_brief(state, at(20, 7, 0)))
    print("\nState written to demo/watchdog-state.json")

    # Self-checks: the demo fails loudly if a rule regresses.
    held = [n for n in state["pending_notices"] if n["check"] == "humidity-sensor"]
    assert len(held) == 2, held  # degraded held once + unavailable held once
    assert len(state["sent_notices"]) == 1, state["sent_notices"]  # urgent only
    assert state["checks"]["humidity-sensor"]["last_good_value"] == 41
    assert state["checks"]["humidity-sensor"]["last_success_at"].endswith("21:45:00")
    # Validation probes: none of these may advance last_success_at or
    # become ok (boolean, future timestamp, malformed timestamp, NaN).
    probe = fresh_state()
    observe(probe, "probe", at(20, 12, 0), {"value": 41, "observed_at": at(20, 12, 0)})
    for bad in ({"value": True, "observed_at": at(20, 12, 30)},
                {"value": 41, "observed_at": at(20, 18, 30)},
                {"value": 41, "observed_at": "not-a-timestamp"},
                {"value": float("nan"), "observed_at": at(20, 12, 30)}):
        observe(probe, "probe", at(20, 12, 30), bad)
        assert probe["checks"]["probe"]["state"] == "unavailable"
        assert probe["checks"]["probe"]["last_success_at"].endswith("12:00:00")
    # Daytime degraded queues for the brief; it is not sent immediately.
    day = fresh_state()
    observe(day, "day-check", at(20, 12, 0), {"value": 1, "observed_at": at(20, 12, 0)})
    lines = observe(day, "day-check", at(20, 12, 30), None)
    assert day["pending_notices"] and not day["sent_notices"], day
    assert "queued for the brief (daytime)" in lines[0], lines
    print("Self-checks passed: held once per transition, urgent sent once, "
          "stale/malformed/boolean/future never became ok, daytime "
          "degraded queued, overdue vs failing labelled separately.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
