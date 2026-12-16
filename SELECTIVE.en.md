# UIM/SID 0.7.0 — Selective Defense
[Português (Brasil)](SELECTIVE.md)

First application-layer intervention, limited to UIM's own laboratory service. Real TCP on 127.0.0.1 with ephemeral port; two fixed one-byte operations: test workload and synthetic essential channel. The system refuses the test operation during a temporary lease while preserving the essential operation. Does not refuse the TCP connection or modify firewall, routes, processes, files or external services. No persistent server, elevation, remote command or automatic sensor-decision integration.

## Safety lifecycle
Local proposal for the sole permitted target (lab.workload), integer duration 1–30 s, explicit confirmation with single-use token valid for 10 s, one lease at a time, no renewal while active. Expiry checked before each decision; manual rollback; context exit releases state. Clock fault releases restriction and prevents new leases in that instance. Essential channel is never a target. In-memory audit limited to 64 events, no tokens, IPs or user data. Not a forensic record. Demo uses controlled clock to accelerate expiry, not proof of real-duration testing. Approval is local to lab instance, not production operator authentication.

## Run (ordinary PowerShell)
```powershell
cd "$HOME\Desktop\UIM-SID"
py -3 -B core/selective.py --demo
py -3 -B core/doctor.py --self-test --require-trust
```
Expected: allow → deny (test workload); essential allow; after_rollback allow; after_expiry allow; active_after false; os_enforcement false. 197 expected tests (177 previous + 20). No system modifications.

## Limits and next gates
0.6.7: 177 tests passed on local Windows (2026-12-16), official signature still absent. 0.7.0: 79-file inventory; new manifest inventory is not automatically compatible with older inventories. Lab verification does not establish distribution provenance. Before OS enforcement adapters, require protected installation, independent provenance, essential service policy, specific authorization, independent rollback, failure testing and isolated environment. No production defense in this release.
