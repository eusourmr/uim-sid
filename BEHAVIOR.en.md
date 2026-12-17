# 0.7.4 — Behavior & Trust
[Português (Brasil)](BEHAVIOR.md)

Two separate no_std logical engines without heap, unsafe or external Cargo dependencies: normalized local event behavior and cooperative metadata limits. The std CLI offers local replay and network observation. Neither engine authorizes DAL, blocks the OS or attributes activity to AI. Native security event collection remains unimplemented. Thresholds are experimental heuristics, not calibrated production parameters.

## Behavior
Instance per single observation context; caller supplies events with nonzero increasing u64 sequence, nondecreasing u64 monotonic seconds, nonzero u32 alias and failure/success/change category. Alias is a source pseudonym, not verified identity. Do not mix resources/contexts in one instance. Sliding 60 s window, 64 events; expire at age >=60. No event eviction on saturation; mark loss, preserve saturation gap until 60 s after last drop. Reject old/duplicate sequences. Clock rollback clears events and latches instance; explicit sensor gap persists until new instance. Signals may coexist, not proof of attack.
| Bit | Signal | Condition |
|---|---|---|
| 1 | Persistence | >=5 failures for one alias |
| 2 | Distribution | >=12 failures, >=6 aliases |
| 4 | Burst cadence | >=8 failures aged <5 s |
| 8 | Correlation | >=5 failures and >=1 change in window |
| 16 | Saturation | event dropped in window |
| 32 | Gap | clock fault or declared coverage gap |

No remote report enters behavior engine. Spoofed identifiers, reordered events, intense benign traffic and baseline drift remain error sources; caller must validate provenance and separate contexts.

## Cooperative trust
Up to 8 locally provisioned aliases (zero disabled), 16 global active reports, up to 4 per peer. Report: peer u32, nonzero 16-byte id, issued/expires u64, validity 1–600 s, issued <= now < expires. Deduplicate peer/id among active reports; do not evict others to admit new records. Revocation removes reports and rejects admission within instance. Clock rollback clears and latches. Maximum outcome review_only. Quota limits occupancy, not network/CPU rate; identity is caller-supplied metadata, not authentication. No persistence, Sybil defense, automatic integration with Ed25519 v2 Store, cross-session protection or replay protection after expiry. Reports are not independent sources. Next gates: authentication before admission, persistent rate/resource quotas, broker limits and compromised-peer tests.

## Real network baseline
Eight valid Linux namespace total TCP samples form an integer moving mean; from ninth, increase of at least 8 connections and at least 2x mean yields review and does not train reference. Other values update window. Missing metric resets baseline. Not attack detection, does not observe Windows connections in this release. Measures established connections, not attempts; do not infer authorship. Windows and platforms lacking metric yield missing.

## CLI and tests
--behavior-conformance: 17 scenarios (9 behavior, 8 quotas); --behavior-replay: ASCII TSV stdin, up to 64 KiB and 1024 records, no command path input, format sequence TAB at TAB alias TAB kind, single context, increasing sequence, EOF terminates. Returns final aggregates and OR of observed signals; provenance_verified=false. No raw data or alias logging. Use only authorized normalized or synthetic events.
--baseline N: 1–120 samples, approximately 1 s interval, JSONL, no persistence. Doctor includes 18 governance +22 ODP +17 behavior/trust vectors. Menu 6 lab, 7 baseline 12 samples.
65 expected Rust tests (38 prior +13 behavior +10 limits +4 CLI); 205 Python preserved. Qualification pending. Prior 0.7.3 passed 38 tests on Ubuntu WSL 2 x86_64, 40 vectors, Doctor RSS 2379776 bytes and observation peak 2514944 bytes over 10 samples; do not compare partial functionality with full Python agent.

```bash
cd ~/UIM-SID
git pull --ff-only origin main
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo build --release --locked --offline --manifest-path rust/Cargo.toml
./rust/target/release/uim-native --doctor
./rust/target/release/uim-native --behavior-conformance
./rust/target/release/uim-native --baseline 30
printf '1\t1\t1\tfailure\n2\t2\t1\tfailure\n3\t3\t1\tfailure\n4\t4\t1\tfailure\n5\t5\t1\tfailure\n' | ./rust/target/release/uim-native --behavior-replay
```
Next: experimental OpenWrt, preserving authentication and adversarial evaluation gates. [Positioning](POSITIONING.en.md).

## 0.7.5 update
0.7.4 passed 65 tests and 57 vectors in each of Windows and WSL 2. [Edge profile](EDGE.en.md) adds in-memory fixed-window admission rate quotas and a bounded synthetic benchmark; not authenticated rate limiting or physical router validation. Windows baseline now has TCP input when available. No market superiority established.
