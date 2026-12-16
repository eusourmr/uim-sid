# UIM/SID 0.6.4 — Immunity Control Center
[Português (Brasil)](CONTROL.md)

Native Tk panel, independent of core, no browser, HTTP server or external framework. Ordinary terminal, refreshes every 2 seconds, displays up to four recent separate sessions and 100 recent changes. Recent means a sample within 90 seconds, not proof of an active process or protection. Closed, stale or future-clock sessions are not presented as recent. History is not proof of incident or log authenticity.

## Windows usage
In project directory:
```powershell
.\windows\control.cmd
```
Click "Observe 120 s / Observar 120 s" to launch a bounded read-only session without elevation. Closing the window does not stop an already started session; it ends by duration. Security may be unavailable in an ordinary terminal. For existing Broker sessions add `--history` to receive (not send); do not elevate dashboard. History is opt-in; runs without option do not record history. Default LOCALAPPDATA/UIM-SID/history.db on Windows, ~/.uim-sid/history.db elsewhere. Review and protect directory permissions. Panel accepts `--history PATH` for another database. Headless fallback: `py -3 -B core/dashboard.py --json`.

## Limits and privacy
SQLite stores up to 16 session summaries and 512 lifecycle/state-change events, seven-day retention (purge on write; expired records hidden on read). Limit 1024 SQLite pages, dependent on page size. No IP, raw logs, usernames, PID, private keys, fingerprints or evidence content. Stores categories, states, aggregate counts and resource usage. Panel reads whitelisted metadata only, does not modify database; observer button explicitly starts another process. History failure never authorizes containment. Old data may remain in free pages; not secure erasure. Database is not tamper-proof. No external export, persistent sending queue, policy editor, external alert, enforcement or real recovery.

## Qualification
`py -3 -B core/doctor.py --self-test --require-trust` — 134 expected tests; temporary history demonstrates start, deduplication and closure. Tk interface needs separate visual local test. Metrics are per-process samples, not simultaneous benchmark. Release signing, protected service, physical inter-device transport, persistent queue and endurance testing remain pending.
