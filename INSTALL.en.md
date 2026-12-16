# UIM/SID 0.4.0 — Installation and validation

[Português (Brasil)](INSTALL.md)

**Experimental, observation only.** [Apache 2.0](LICENSE) license. Does not modify settings, block, install services, request automatic elevation or transmit telemetry. Python 3.9+ and Git for updates and integrity comparison. Windows is the platform for the new observer; Linux retains the SSH adapter, macOS retains JSONL input. Do not install on closed routers/firewalls.

## 1. Update in a normal PowerShell terminal

If you already cloned:
```powershell
cd "$HOME\Desktop\UIM-SID"
git pull --ff-only origin main
py -3 -B core/uim.py --version
py -3 -B -m unittest discover -s core -v
```
Otherwise clone into a new directory, without deleting existing files:
```powershell
cd "$HOME\Desktop"
git clone https://github.com/eusourmr/uim-sid.git UIM-SID
cd UIM-SID
```
Expected: 0.4.0 and 24 passing tests. Expected results are not completed validation.

## 2. Native diagnostics (not elevated)

```powershell
py -3 -B core/observer.py --once
```
Or readable presentation:
```powershell
.\windows\start.cmd --once --human
```
The observer uses Windows event and TCP APIs without PowerShell in the read loop. The session starts without replaying history. Security access may be denied; System may remain readable. Numeric errors are reported when available. ready indicates access, not coverage of every event. Compare Python process memory with the previous diagnostic only as a reference across different processes.

## 3. Continuous observation (not elevated)

```powershell
.\windows\start.cmd --human
```
Ctrl+C stops it. Each approximately five-second cycle includes an established IPv4+IPv6 TCP count when available and CPU/memory data for the observer process. It does not identify each connection, inspect traffic or classify anomalies as attacks. The descriptive baseline uses up to 30 previous samples, with 12 for warmup; it is not persistent and makes no decisions. Latency depends on queries. Failures and gaps are reported, but not all loss/resets can be detected. Containment remains simulated and action=none. Authentication counting uses arrival time, up to five failures in 60 seconds by default, not event timestamps.

## 4. Isolated Security sensor probe

Before running elevated code, review its origin and source, verify the local reference and confirm authorization. In an administrator PowerShell, only for an isolated sensor probe:
```powershell
cd "$HOME\Desktop\UIM-SID"
py -3 -B core/windows_native.py --once
```
Expected: ready for Security and System, and heartbeat. Do not elevate the whole observer: it refuses this condition. No privileged service, IPC or automatic permission delegation is implemented; the isolated probe does not grant persistent access to the ordinary observer. The standalone sensor in continuous mode may emit source IPs; do not share raw data.

## 5. Integrity and updates

The observer compares runtime files to SHA-256 of local Git HEAD (normalizing CRLF/LF), or a local commit supplied via --reference HASH. A mismatch prevents startup; unavailable verification is reported but does not prevent observation. This is not a digital signature, does not attest HEAD provenance or protect against compromise of the verifier itself. .gitignore prevents Python cache false alarms. Compare hashes with a reference obtained through a trusted channel.

Optional remote check, without installing:
```powershell
py -3 -B core/observer.py --check-update --human
```
The explicit GitHub query compares commits; different does not necessarily mean remote is newer. It does not download or execute updates automatically.

## 6. Regression and Linux

Windows:
```powershell
Get-Content core/demo.jsonl | py -3 -B core/uim.py --simulate
```
Four observe and one alert, no action. Linux with systemd and OpenSSH:
```sh
python3 -B -m unittest discover -s core -v
journalctl -n 0 -f -o json _COMM=sshd + _COMM=sshd-session | python3 -B core/uim.py --input journal --alerts-only
```
Use authorized logs only. The legacy PowerShell sensor remains available; it is not required for the new observer.

## 7. Limits and removal

Observed IDs: Security 4625, 4946–4948 and 1102; System 7040 and 7045. Changes do not prove intrusion; failures without valid IPs are uncertain. Availability depends on auditing, permissions and event providers. Do not modify auditing or expose services for testing. There is no operational protection, actual blocking, signed releases, gateway integration or firmware support. Synthetic tests do not prove effectiveness. To remove, stop the process; no service is installed. Review data and paths before sharing reports.
