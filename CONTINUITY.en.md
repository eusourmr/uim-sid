# UIM/SID 0.6.6 — Cooperative Continuity
[Português (Brasil)](CONTINUITY.md)

Optional SQLite outbox separate from history and trust. Up to 64 signed v2 envelopes, 8 per batch, 5 attempts, original validity up to 600 s. Transactional reservation before sending, minimum 40 s delay increasing to 240 s. No automatic renewal or retry. TLS transport receipt removes accepted/duplicate; rejected capacity remains. Exhausted entries remain until expiry. Purge on operation, not secure erasure. Protect files using ACL. No private keys in database, daemon, remote command or enforcement.

## Experimental use
After provisioning identity and trust per TRUST.en.md and TRANSPORT.en.md, replace placeholders:
```powershell
py -3 -B core/outbox.py add --queue QUEUE --local-public PUBLIC --trust-db TRUST --peer-cert PEER_CERT --input REPORT
py -3 -B core/outbox.py status --queue QUEUE --local-public PUBLIC
py -3 -B core/outbox.py flush --queue QUEUE --local-public PUBLIC --trust-db TRUST --peer-cert PEER_CERT --private PRIVATE --cert LOCAL_CERT --host PRIVATE_IPV4 --allow-lan
```
Authorized receiver must be available. No port forwarding or firewall changes. Partial failure may have committed reports; repeating an envelope does not duplicate active reports. Recorded revocation prevents new flush. Outbox is not forensic record; receipt does not establish truth. Dashboard shows approximate time since process creation.

Qualification: 163 expected tests including simulated reservation and persistence; real TLS loopback tested separately. Queued delivery between devices and release signing pending.
