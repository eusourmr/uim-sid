# UIM/SID 0.6.3 — Secure Cooperation
[Português (Brasil)](TRANSPORT.md)

Experimental mutual TLS 1.3 transport using device Ed25519 certificate, explicit TRUST enrollment, exact certificate pinning and batch receipt. No DNS, public CA, automatic discovery, cloud, public ports, daemon, forwarding, remote commands or enforcement. V2 envelope signature remains mandatory; sender must match TLS identity. Self-signed certificate valid for 30 days, manual renewal to a new file and authenticated redistribution. Identity key reused for TLS in this experimental stage; key separation and automated rotation remain pending.

## Qualification without administrator
In project directory, with optional cryptography already installed:
```powershell
py -3 -B core/doctor.py --self-test --require-trust
```
118 expected tests (104 previous + 14 new), including real loopback TLS exchange of synthetic evidence. No firewall changes or permanent identity. Doctor samples memory before importing trust, after crypto and after TLS lab; not continuous peaks. Core and sensor without signed option do not import trust. Default doctor without --require-trust still executes transport tests when dependency is installed.

## Two authorized devices (lab)
First configure identities and enroll each other's public key in separate databases according to TRUST.en.md. Verify fingerprints independently. Generate certificate using existing encrypted private key:
```powershell
py -3 -B core/transport.py cert-create --private PRIVATE_KEY --out NEW_CERTIFICATE
```
Share only certificate and public identity; confirm certificate with authorized operator and distribute over trusted channel. Never share private key. On B use actual authorized interface private IPv4; on A use B's same address. Replace placeholders:
```powershell
py -3 -B core/transport.py receive --host PRIVATE_IPV4_B --allow-lan --private KEY_B --cert CERT_B --peer-cert CERT_A --db DB_B
py -3 -B core/transport.py send --host PRIVATE_IPV4_B --allow-lan --private KEY_A --cert CERT_A --peer-cert CERT_B --db DB_A --input SIGNED_REPORT_FOR_B
```
Run on separate devices. Export report first with trust.py. Default 127.0.0.1 only; explicit loopback/RFC1918 IPv4 only; do not expose to Internet, forward router ports or disable firewall. If network policy does not allow, stay on loopback. Receiver waits up to 30 s for one connection; handshake and exchange have separate 8 s limits. Up to eight 4 KiB envelopes, one batch per session, no persistent queue or automatic reconnect. On partial failure some reports may have been committed; manual retransmission of same unexpired envelope is idempotent. Receipt confirms acceptance, duplication or capacity, not truth or enforcement.

## Aegis
Broker receiver can consult existing signed database: `--signed-db PRIVATE_DB --identity-public LOCAL_PUBLIC_IDENTITY`. Do not combine with legacy HMAC. State distinguishes trust model; signed reports are still not independently verified evidence. No enforcement command, external alert or OS process identity. Protect database with ACL; no integrity proof against compromised account. Two-device qualification, DoS resistance, release signing, persistent queue and secure service remain pending.
