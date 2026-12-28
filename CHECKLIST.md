# The 15-minute watchdog audit

A free, no-signup audit for any scheduled AI-agent or home-monitoring check. Score one point for each "yes". Answer for the system as it runs today, not as you intend it to run.

## 1. Prove it ran

- [ ] 1. Does every check record when it last succeeded?
- [ ] 2. Is the observation time stored separately from the fetch time, so stale data cannot masquerade as fresh?
- [ ] 3. Does a check that misses its expected interval become visibly degraded or failed, rather than silently absent?
- [ ] 4. Can you tell, from the state file alone, whether "no alerts" means "all clear" or "nothing ran"?

## 2. Alert once on transition

- [ ] 5. Do alerts fire on state changes (ok to warn, warn to urgent, urgent to recovered) rather than every cycle?
- [ ] 6. Is the previous state persisted between runs, so a restart does not re-alert everything?
- [ ] 7. Does each alert say what changed, the current value, and since when?
- [ ] 8. Is there a recovery message, so you know when a condition clears without checking manually?

## 3. Decide what may wake you

- [ ] 9. Are routine findings held overnight for a morning brief instead of waking you?
- [ ] 10. Is the list of conditions allowed to break quiet hours written down and deliberately short?
- [ ] 11. Does an urgent escalation require corroboration or a rate of change, not a single noisy reading?
- [ ] 12. Have you tested the urgent path end to end, including that it reaches a human?

## 4. Make the brief judge absence

- [ ] 13. Does the morning brief report on the watchdogs themselves, not only on what they watch?
- [ ] 14. Does it list checks that failed, went stale, or never ran, by name?
- [ ] 15. Does it show what was held overnight, with times, so held items are not lost?
- [ ] 16. Would a missing brief itself be noticeable within one cycle?

## 5. Write the reasoning down

- [ ] 17. Does every threshold ship with the reasoning behind it?
- [ ] 18. Are thresholds revised against real data, with the revision dated?
- [ ] 19. Is it documented which checks are read-only, and that watchdogs report rather than control?
- [ ] 20. Could someone else read the state files and spec and explain why last night did or did not wake you?

## Scoring

- **17-20:** Trustworthy. Keep testing the urgent path and revising thresholds.
- **12-16:** Working, with blind spots. Fix the lowest-scoring section first.
- **7-11:** Noisy or silent in ways that erode trust. Start with section 1: prove it ran.
- **0-6:** You have monitoring theatre. Pick one read-only check and rebuild it against [SPEC.md](SPEC.md) before adding more.

## Disclosure

I maintain this repository and I sell the larger build-it-yourself kit it is the free, open core of: [While You're Away](https://gum.co/u/nunxhexd). This checklist and the spec are free, with no signup. Start with the audit; buy nothing unless the full blueprint, templates, and failure lessons would save you real time.
