# UIM/SID 0.7.6 — Operational Hardening

[Português (Brasil)](INSTALL.md)

Experimental: read-only system observation and isolated application-layer defense lab. Python 3.9+, Git, Windows for observer/broker. Apache 2.0.

## 1. Update and diagnostics (ordinary PowerShell)
```powershell
cd "$HOME\Desktop\UIM-SID"
git pull --ff-only origin main
py -3 -B core/uim.py --version
.\windows\start.cmd
```
Expected: 0.7.6 and 219 tests in the qualified environment with optional cryptography installed. Without it, some tests will be skipped; check actual results. Doctor checks local Git integrity, channels, DPAPI, TCP and lab. Security denial in an ordinary terminal is expected. No authenticated signature.

## 2. Integrated session
In ordinary terminal:
```powershell
py -3 -B core/broker.py receive --duration 120
```
In a separate explicitly authorized administrator PowerShell, same Windows account, after reviewing code, provenance, interpreter and directory:
```powershell
cd "$HOME\Desktop\UIM-SID"
py -3 -B core/broker.py send
```
Sensor checks elevation and Security access before connecting. No displayed key or manual copying. Receiver creates temporary DPAPI offer at LOCALAPPDATA/UIM-SID-session.dpapi; expires after 120 s and is removed after authentication or normal termination. Do not update during a session. If stale offer remains after forced termination, confirm both processes stopped and remove only that file:
```powershell
Remove-Item -LiteralPath "$env:LOCALAPPDATA\UIM-SID-session.dpapi"
```
Receiver integrates Security, System and TCP samples, consolidates heartbeats and stops at configured duration (may exceed it due to read latency). Sensor stops on disconnection/send error or Ctrl+C. Summaries measure separate processes; do not sum nonconcurrent peaks. DPAPI and HMAC do not protect against compromise of the same account, authenticate OS process identity or encrypt traffic. No automatic elevation or persistent service. Do not modify firewall, UAC or audit settings. Production elevated code and interpreter require a write-protected installation and provenance verification; this clone is experimental.

## 3. Standalone observer
```powershell
py -3 -B core/observer.py --duration 120 --human
py -3 -B core/shield_lab.py --demo
py -3 -B core/emergency.py --demo
```
No real changes; independent lab models. In-memory descriptive TCP profile; not evidence of threat. Linux retains SSH journal input; macOS JSONL. No firmware support. Removal: stop processes; no service installed.

## 4. Future protocol
See [EMERGENCY.en.md](EMERGENCY.en.md). No real emergency enforcement is implemented.

## 5. Offline cooperation

Run `py -3 -B core/cooperative.py demo` to demonstrate authentication, temporary SQLite memory and replay rejection. Broker closure now acknowledges each batch and negotiates authenticated shutdown; both processes must be 0.7.6. See [COOPERATIVE.en.md](COOPERATIVE.en.md). Real exchange requires explicit pair provisioning outside the repository in a private directory. No remote service, blocking command or external notification is executed.

## 6. Operational correlation

Doctor includes `[correlation_lab]`. Broker and observer emit `[correlation]` on state changes; Broker also every six batches. PID network data are aggregated and discarded, without executable identity. To include existing cooperative memory, receiver only, use `--peer-db PRIVATE_PATH --local-id LABEL`. File must exist. Category overlap does not establish common origin or causality. Aegis remains review-only, no enforcement. See [CORRELATION.en.md](CORRELATION.en.md).

## 7. Optional asymmetric identity

See [TRUST.en.md](TRUST.en.md). For full qualification explicitly install `requirements-trust.txt` and run `py -3 -B core/doctor.py --self-test --require-trust`. Without dependency, core remains operational and signed tests are skipped, never counted as passed.

## 8. Secure transport

See [TRANSPORT.en.md](TRANSPORT.en.md). Full doctor includes real loopback mutual TLS with synthetic reports. No second device or administrator required. Explicitly authorized LAN transport, no persistent service.

## 9. Control center

Run `.\windows\control.cmd` in ordinary terminal. See [CONTROL.en.md](CONTROL.en.md). Opt-in history, no network service or enforcement.

[Resilience and managed stop](RESILIENCE.en.md).

[Cooperative continuity outbox](CONTINUITY.en.md).

[Release provenance and signed manifest](PROVENANCE.en.md). Lab does not establish official release signing.

[Selective defense lab](SELECTIVE.en.md). Real loopback application refusal, no OS enforcement.

[Rust native foundations and conformance](NATIVE.en.md). Rust qualification is separate from the Python doctor.

Native console: rebuild with `cargo build --release --locked --offline --manifest-path rust/Cargo.toml`, then `windows/native.cmd`. See [roadmap](ROADMAP.en.md).

[ODP laboratory specification](PROTOCOL.en.md): console option 3 or `--protocol-conformance`; rebuild the native executable first.

[Native metrics and WSL 2](PORTABILITY.en.md). Native doctor: `cargo run --locked --offline --manifest-path rust/Cargo.toml -- --doctor`.

[Behavior & Trust](BEHAVIOR.en.md): `--behavior-conformance`, `--baseline 30`; rebuild after update.

[Edge profile](EDGE.en.md): `--edge`, `--edge-benchmark`; rebuild after update. No router installation yet.

[Interoperability](INTEROP.en.md): `--evidence-lab` and `python -B core/interop.py demo`; rebuild before running bridge.

## Candidate 0.7.7
Main remains at 0.7.6. To test the candidate in an authorized environment, consult the guide below. Local regression passed; physical pilot and human evaluation pending. Do not use as production protection.

[Candidate guide](https://github.com/eusourmr/uim-sid/blob/release/0.7.7-cooperative-pilot/PILOT.en.md)
