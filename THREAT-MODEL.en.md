# UIM/SID cooperative threat model — draft 1
[Português (Brasil)](THREAT-MODEL.md)

Assets: local authority, availability, privacy, integrity, audit and recoverability. Boundaries: sensors, policy, peers, authorization, adapter and independent recovery. Adversary may compromise peers, forge metadata, flood endpoints, tamper with unprotected local files and interfere with clocks. Full OS compromise is outside guarantees. Public design review, not independent audit.

| Threat | Current boundary | Required gate |
|---|---|---|
| False report/compromised peer | Remote review only; signature does not prove truth. | Local validation, independence, per-peer quotas. |
| Tampering/replay | Exact equality, sequence and in-memory state. | Signature, nonce, persistent revocation. |
| Forged authority | Synthetic confirmation, not access control. | Authentication, protected installation, privilege separation. |
| Clock/process/power | Rollback releases memory state; no OS effect. | Independent watchdog and restart recovery. |
| False receipt | Unknown/failed result blocks next lease. | Authenticated independent probe, durable audit. |
| Saturation/DoS | Fixed state, 1 pending/active, 2 activations; no ODP listener. | Broker, parser, queue, CPU bounds, load tests. |
| Supply-chain tampering | Local inventory and lab; extras unchecked. | Signed distribution, closed inventory, independent verifier. |
| Critical outage | Essential/external targets rejected. | Real dependency mapping, rollback and isolated pilot. |

No production enforcement, public ODP listener, retaliation or external commands. Authenticity, evidence quality, authority and recovery are independent properties. Advance only on measured results and independent review.
