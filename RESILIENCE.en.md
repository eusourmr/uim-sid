# UIM/SID 0.6.5 — Resilient Immunity
[Português (Brasil)](RESILIENCE.md)

Redesigned center, PT-BR/EN selector, 120–3600 s duration, timeline filter, read-only default policy, dashboard working set, separate states and reasons. Simplified vector shield in Tk. Panel-launched observer inherits private stdin; EOF requests cooperative stop, including panel close or parent loss. Not a network command. Does not stop Broker or other observers. Window waits for child exit; blocked native reads may delay stop. No automatic forced termination.

Recent report does not prove active process. Stale, future, closed and unsampled reports are distinguished. Coverage gap is not an attack. Reader rejects duplicate JSON fields and inconsistent coverage or normal state. History remains tamperable. Displayed policy is repository default, not necessarily policy of external sessions. No policy editing, blocking, persistent service or elevation.

Qualification: 149 expected tests (134 + 15). Run full doctor and open windows/control.cmd. Test both languages, start and early stop, history and dashboard memory. Release signing, service watchdog, real recovery, persistent queue and endurance qualification remain pending.
