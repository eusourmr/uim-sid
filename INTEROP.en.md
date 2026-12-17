# 0.7.6 — Interoperability
[Português (Brasil)](INTEROP.md)

Experimental read-only profile. Rust core remains no_std with no external Cargo dependencies or enforcement authority. Event bridge uses Python 3.9+ standard library; not an entirely Rust Event Log/journal collector. No service installation, permission or firewall changes, listeners or third-party decision execution.

## Aggregate evidence
New engine separate from legacy Behavior: fixed 60 s window from first observation/reset; three saturating u64 counters for failures, successes and changes; up to 32 failure aliases with per-alias counts. Repetition does not consume new slots. Changes have an independent counter regardless of alias saturation. Beyond 32 aliases total count is preserved and gap flagged, but individual attribution lost. No raw record preservation or fairness guarantee; not a forensic trail. Does not replace prior sliding window. Increasing sequence and nondecreasing clock; rollback latches instance. Experimental persistence >=5 per alias, distribution >=12 failures and >=6 tracked aliases. No signal implies attack or authorization.
--evidence-replay accepts TSV sequence TAB at TAB alias TAB kind, up to 64 KiB/1024 records, EOF, one context; integer seconds, nonzero pseudonymous aliases. Emits last-window aggregates and observed peaks/signals. --evidence-lab tests 10,000 repeated failures followed by a change and reports structure size. No traffic generated. Count preservation is not individual evidence preservation. Menu 10.

## Local bridge
core/interop.py windows: four polls of existing Event Log sensor, 2 s between polls, starts at current high-water mark (no historical replay), ordinary PowerShell. Security/System may be unavailable; do not elevate or change ACL. Monotonic arrival time, not original event time. Failures without valid IP mark gap and do not invent origin. Service, firewall and audit-clearing changes pass as change. No IP, PID, name or XML emitted. 256 event limit; coverage always partial or unknown, backlog possible. Not a continuous monitor. Channel statuses and gaps remain in bridge envelope, not Rust aggregate.
core/interop.py journal: reads JSONL journal export on stdin, up to 256 KiB/256 lines/16 KiB per line. Requires single boot, distinct cursors, ordered monotonic timestamps; only SSH failures recognized by existing normalizer. Does not verify export authenticity or completeness. Empty => unknown, null aggregate. Numeric alias allocated locally per batch and discarded after execution. Bridge executes only current clone's release binary with matching version and --evidence-replay, no shell; version comparison is not a signature. Imported reports never grant authority.
```powershell
cd "$HOME\Desktop\UIM-SID"
git pull --ff-only origin main
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo build --release --locked --offline --manifest-path rust/Cargo.toml
.\rust\target\release\uim-native.exe --doctor
.\rust\target\release\uim-native.exe --evidence-lab
py -3 -B core/interop.py demo
py -3 -B core/interop.py windows
py -3 -B core/doctor.py --self-test --require-trust
```
```bash
cd ~/UIM-SID
git pull --ff-only origin main
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo build --release --locked --offline --manifest-path rust/Cargo.toml
./rust/target/release/uim-native --doctor
./rust/target/release/uim-native --evidence-lab
python3 -B core/interop.py demo
set -o pipefail
journalctl -b -n 128 -o json --no-pager _COMM=sshd _COMM=sshd-session | python3 -B core/interop.py journal
```
WSL may lack sshd or accessible events; empty result does not mean absence of threat. Do not create failed logins, install SSH or change permissions for this test.

## External interoperability
wazuh: authorized alerts.json JSONL, accepts id, rule.groups authentication_failed/authentication_failures and valid data.srcip. crowdsec: JSON alert list (cscli alerts list -o json), accepts id, scenario crowdsecurity/ssh-bf or crowdsecurity/ssh-bf_user-enum, source.scope Ip and valid ip/value. Deduplicate by id within batch; no persistence, authentication, API connection or decision execution. Only counts of alerts and reported sources, never expand events_count into local events or mix multiple targets in local engine. Unrecognized records ignored; malformed JSON rejected. Experimental import, not certified plugin. OCSF/Sigma/STIX/TAXII/CACAO and native GUI remain planned.
```bash
python3 -B core/interop.py wazuh < alerts.jsonl
python3 -B core/interop.py crowdsec < alerts.json
```
References: https://documentation.wazuh.com/current/user-manual/ruleset/ruleset-xml-syntax/rules.html ; https://docs.crowdsec.net/docs/cscli/cscli_alerts_list/ ; https://docs.crowdsec.net/docs/notification_plugins/intro/ ; https://www.freedesktop.org/software/systemd/man/latest/journalctl

## ODP encoding
Canonical unsigned laboratory encoding, serialization only, no decoder, signature, authentication or transport. Four ASCII tag bytes + binary version 01. IDs 16 bytes, digests 32 bytes, big-endian u64 integers except duration u16, enums/boolean one byte. Order:
| Contract | Tag + version | Bytes | Fields |
|---|---|---:|---|
| DEE | UIMD + 01 | 118 | id, issuer, recipient, resource, digest, source, issued, expires |
| DAL | UIML + 01 | 191 | session, sequence, authority, resource, evidence_id, evidence_digest, policy, plan, duration, proposed_at, approval_expires |
| DRR | UIMR + 01 | 81 | session, sequence, resource, plan, reason, rollback_reported, probe, result |
DEE source LocalLab=1 LegacyPeer=2; DRR reason Manual=1 Expired=2 Revoked=3 ClockFault=4; rollback_reported false=0 true=1; probe Restored=1 NotRestored=2 Unknown=3; result Restored=1 Failed=2 Unknown=3. Serialization does not validate fields or prove recovery. [Protocol](PROTOCOL.en.md).

## Qualification
0.7.5 locally qualified Windows (82 tests) and Ubuntu WSL 2 (78), 60 vectors each; peaks 4186112/2568192 bytes respectively, baseline 30. Legacy test dropped 9872/10000 events; motivates aggregation. 0.7.6 expects 98 Rust tests Windows, 94 Linux/macOS, 219 Python (14 new); 60 prior vectors preserved, additional evidence and layout unit tests. CI includes bridge→Rust demo. No current confirmed qualification. No native Rust security event collector, independent recovery or GUI in this stage. Next: Cooperative Pilot, authentication and actual evaluation.

## Qualification update — 2026-12-17
0.7.6: local regression passed, 219 Python, 98 Rust Windows, 94 Rust WSL 2. 0.7.7: 228 Python, 98 Rust Windows, 94 Rust WSL 2; loopback TLS with synthetic data. Does not establish full coverage, physical pilot or OS enforcement.
