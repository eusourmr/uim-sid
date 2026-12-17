# 0.7.7 — Cooperative Pilot (candidate)
[Português](PILOT.md)

Windows: after obtaining reviewed code and installing Python, open `windows/welcome.cmd --lang en` as a normal user. Choose dashboard, diagnostics, demo or professional options. Linux: `python3 -B core/welcome.py --lang en` (Windows dashboard unavailable). No service or full protection. Demo requires optional requirements-trust.txt; loopback and temporary identities only.

## Authorized pilot
Review source and dependencies; use authorized private network, synchronized clocks and private directories outside Git. Verify parent ACL on Windows. No admin. Replace placeholders; Linux uses python3 instead of py -3.

On each device: `py -3 -B core/pilot.py init --directory NEW_PRIVATE_DIR`. Keep long unique passphrase; do not overwrite partially created identity. Share only identity.public.json and identity.cert.pem. Independently confirm full fingerprint and certificate.
Both: `py -3 -B core/pilot.py enroll --directory DIR --peer-public PEER_PUBLIC --peer-cert PEER_CERT --expected VERIFIED_FP`.
A: `py -3 -B core/pilot.py queue --directory DIR --peer-cert CERT_B --kind coverage.gap` (manual test report, not detection).
B: `py -3 -B core/pilot.py receive --directory DIR --peer-cert CERT_A --host PRIVATE_IP_B --allow-lan`.
A: `py -3 -B core/pilot.py flush --directory DIR --peer-cert CERT_B --host PRIVATE_IP_B --allow-lan`.
No port forwarding or firewall disable. Use local demo if network policy forbids. Use `status --directory DIR` and `revoke --directory DIR --peer FP` with core/pilot.py.

8 total keys including revoked, 8 active reports per peer, 64 queued envelopes, 5 attempts, original expiry, one-shot pinned mutual TLS. Revocation removes incoming reports and prevents new pilot transfers; queued items expire. No discovery, automatic retries, remote commands or OS action. Distinct keys do not prove independent devices. Do not modify pilot databases with legacy tools.

## Gate
0.7.6 locally qualified: 219 Python, 98 Rust Windows, 94 WSL 2, 60 vectors. 0.7.7: 228 Python tests expected; regression, human visual tests and two physical devices pending. WSL is not a second physical device. No signed installer.
