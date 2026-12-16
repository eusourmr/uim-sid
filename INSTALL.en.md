# UIM/SID 0.5.0 — installation and validation
[Português (Brasil)](INSTALL.md)

Experimental, observation and in-memory lab only. Apache 2.0. Python 3.9+ and Git. No actual blocking, persistent service, automatic elevation, telemetry or external dependencies.

## 1. Update (ordinary PowerShell)
```powershell
cd "$HOME\Desktop\UIM-SID"
git pull --ff-only origin main
py -3 -B core/uim.py --version
py -3 -B -m unittest discover -s core -v
```
Expected: 0.5.0 and 38 tests. If not cloned, use git clone https://github.com/eusourmr/uim-sid.git UIM-SID in a new directory.

## 2. Observation and benchmark
```powershell
py -3 -B core/observer.py --once --human
py -3 -B core/observer.py --duration 120 --human
```
The observer refuses elevation. Uses native APIs, TCP counts, process memory, CPU after five seconds, final summary and descriptive profile of up to 30 previous samples (12 warmup). Above/below range is not a threat. No profile persistence. Ctrl+C stops it. --check-update explicitly queries GitHub and installs nothing.

## 3. Local broker (two windows)
Review source and provenance before executing any elevated sensor. In an ordinary terminal run:
```powershell
py -3 -B core/broker.py receive
```
Receiver displays a random session secret; do not share it or paste it into chats or commands. In a separate authorized administrator PowerShell, in the same directory, run:
```powershell
py -3 -B core/broker.py send
```
Enter/paste the secret only at the hidden sensor prompt. Sensor reads Security only and sends normalized events to the receiver. Receiver runs without elevation; the ordinary observer can continue in a third window for System/TCP. Port 48157 binds exclusively to 127.0.0.1; mutual HMAC authentication, sequence and size bounds, no remote commands, no payload encryption, no authenticated OS identity. Secret valid for one session; no automatic reconnection. Timeout or disconnect terminates and reports a gap; Ctrl+C stops both windows. Do not share the secret or raw logs. No persistent privileged service, automatic delegation or unified dashboard. Elevated code must come from a trusted directory and interpreter; local Git comparison does not prove provenance. Do not change audit or firewall settings to test.

## 4. Containment lab
```powershell
py -3 -B core/shield_lab.py --demo
```
Demonstrates simulated lease and reversal, documentation IPs only, up to 60 s and 16 leases. No real rule or connection changes. action=none, applied=false. Model not automatically connected to decisions.

## 5. Limits
SHA-256 comparison to local Git normalizes CRLF/LF; does not verify signatures. Unavailable comparison blocks broker; observer only reports. Security events 4625, 4946–4948, 1102 and System 7040/7045 depend on access and auditing; initialization skips history. Failure/gap reporting cannot cover every possible loss. Synthetic tests do not demonstrate actual protection. Linux: SSH adapter via journalctl -n 0 -f -o json _COMM=sshd + _COMM=sshd-session | python3 -B core/uim.py --input journal --alerts-only. macOS: JSONL. No production or firmware support. To remove, stop processes; no installed service.
