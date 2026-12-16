# UIM Core 0.3.0 — Installation and validation
[Português (Brasil)](INSTALL.md)

**Experimental; observation only.** Does not change firewalls, block connections, install services, start automatically or require cloud access. Source is public; Apache 2.0 license.

## Requirements
Python 3.9+; Git optional if downloading ZIP. Linux with systemd/journald and OpenSSH for the live log adapter. Windows: experimental native event sensor; macOS: normalized JSONL only. Do not install directly on firmware, routers or closed firewalls.

## 1. Obtain
Download https://github.com/eusourmr/uim-sid/archive/refs/heads/main.zip and extract, or:
```sh
git clone https://github.com/eusourmr/uim-sid.git
cd uim-sid
```
For ZIP, open the extracted uim-sid-main directory. Run commands inside it. The main branch ZIP changes over time; check the version.

## 2. Check version and test (Linux/macOS)
```sh
python3 core/uim.py --version
python3 -m unittest discover -s core -v
python3 core/uim.py < core/demo.jsonl
```
Expected: 0.3.0, 15 passing tests, four observe decisions and one alert, all action=none. Examples are synthetic, not real attacks.

Windows (PowerShell):
```powershell
py -3 core/uim.py --version
py -3 -m unittest discover -s core -v
Get-Content core/demo.jsonl | py -3 core/uim.py
```

## 3. Observe SSH on Linux (authorized device)
On a Linux lab machine with OpenSSH and journald, open a terminal:
```sh
journalctl -n 0 -f -o json _COMM=sshd + _COMM=sshd-session | python3 core/uim.py --input journal --alerts-only
```
If read permissions are missing, and only if authorized, use sudo for journalctl only:
```sh
sudo journalctl -n 0 -f -o json _COMM=sshd + _COMM=sshd-session | python3 core/uim.py --input journal --alerts-only
```
Do not run Python as root. Field and pattern availability depends on the OpenSSH/journald version and configuration. No output may mean no recognized events or lack of visibility; it does not mean the device is protected. Do not expose SSH to the Internet for testing. Use only a lab and synthetic events. Ctrl+C stops the observer.

## 4. Interpret
The core counts up to five explicit SSH failures from one source within 60 seconds using monotonic arrival time, not event timestamps. The fifth and subsequent failures within the window emit alert; the count saturates at five. Normalized input: schema=uim.event.v1, type=auth.failure, source=IP address. Output includes code, message (en/pt-BR), action=none, source_alias (HMAC with ephemeral per-process key), count and capacity_eviction. The alias is not absolute anonymization. Raw IP and message text are not printed. Tracks at most 1,024 sources, evicts old state under pressure and limits input records to 16 KiB. State and data loss can cause false negatives. Alerts do not prove intrusion, are unauthenticated and do not authorize containment. Sensor integrity is not verified.

## 5. Stop and remove
Ctrl+C; delete the extracted directory if no longer needed. UIM installs no services, firewall settings, credentials or packages. It does not persist data by default; if redirecting output to a file, protect it and bound retention.

## 6. Before permanent deployment
Check tests, measure resource use and false positives, verify actual coverage and log permissions. Do not use as a replacement for firewalls, updates, MFA or existing monitoring. Production support, gateway, firmware and collective immunity are not yet available. Next stage: adapters and validation of reversible containment in a lab.

## 7. Windows native observation
Run from the repository root in PowerShell. Use a normal terminal first. If Security is unreadable, an authorized administrator may grant appropriate log access; do not disable auditing or execution policy.

```powershell
 git pull origin main
 py -3 core/uim.py --version
 py -3 -m unittest discover -s core -v
 .\windows\diagnose.ps1 -NetworkSnapshot
 .\windows\sensor.ps1 -Once | py -3 core/uim.py --policy policy/default.json --simulate --alerts-only
 .\windows\sensor.ps1 | py -3 core/uim.py --policy policy/default.json --simulate --alerts-only
```

Stop with Ctrl+C. The initial cursor skips historical records; the sensor polls new records every five seconds by default. Security IDs 4625, 4946–4948, 1102 and System IDs 7040, 7045 are observed where available. A change is not proof of attack. Authentication failures without a usable IP produce uncertainty. Coverage statuses ready, unavailable, gap and recovered must be reviewed; heartbeat is not proof of coverage. Audit settings are not changed. The optional network diagnostic counts established TCP connections only. Fingerprints are not signature verification; Git cleanliness is not trust. CPU and memory describe the diagnostic PowerShell host, not the whole agent. Simulation never applies containment. The Windows sensor requires real-machine validation; no service or installer is deployed.
