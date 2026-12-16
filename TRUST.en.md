# UIM/SID 0.6.2 — Trusted Immunity
[Português (Brasil)](TRUST.md)

Optional Ed25519 module via pyca/cryptography; no custom primitive. Core and HMAC remain available without dependency. Explicit installation, no automatic download by UIM. Independent device keys; domain-separated SHA-256 fingerprint. Encrypted PKCS#8 private key, hidden passphrase prompt, private directory outside repository. Windows inherits ACL; verify permissions. Never share passphrase or private key. No protection against compromise of the same account, TPM, hardware attestation, release signing or post-quantum certification.

## Qualification
Ordinary PowerShell in UIM directory:
```powershell
py -3 -m pip install --only-binary=:all: -r requirements-trust.txt
py -3 -B core/doctor.py --self-test --require-trust
```
104 expected tests (85 previous + 19 signed). Without dependency, default doctor reports 19 skipped, not passed. If compatible wheel unavailable, use a vendor-supported Python in a separate environment; no automatic build or elevation. Primary dependency pinned, transitive dependencies not hash-locked; distribution remains experimental.

## Experimental offline use
On each authorized device, generate identity in a new private directory:
```powershell
py -3 -B core/trust.py keygen --directory "$env:LOCALAPPDATA\UIM-identity-lab"
```
Share only identity.public.json. Verify the full 64-character fingerprint with the other operator over an independent trusted channel, not the same received file.
```powershell
py -3 -B core/trust.py fingerprint --public PUBLIC_PATH
py -3 -B core/trust.py enroll --local-public LOCAL_PUBLIC --peer-public PEER_PUBLIC --expected VERIFIED_FINGERPRINT --db PRIVATE_DB
py -3 -B core/trust.py export --private LOCAL_PRIVATE --recipient DESTINATION_FINGERPRINT --kind auth.failure --out NEW_REPORT
py -3 -B core/trust.py import --local-public LOCAL_PUBLIC --db PRIVATE_DB --input RECEIVED_REPORT
py -3 -B core/trust.py status --local-public LOCAL_PUBLIC --db PRIVATE_DB
py -3 -B core/trust.py revoke --local-public LOCAL_PUBLIC --db PRIVATE_DB --peer REVOKED_FINGERPRINT
```
Replace placeholders with appropriate paths or fingerprints. Manual reports, maximum lifetime 600 s; authorized transfer outside UIM. Signature does not encrypt data or establish truth or independence. V2 envelope rejects HMAC v1; separate signed database (do not use legacy database). Persistent local revocation removes active reports and prevents reenrollment of same key; rotation requires new key and explicit verification. Up to 256 peers and 256 active reports. SQLite is not tamper-proof; deleted records may remain in free pages. No automatic trust restoration. No blocking, network service or external alerts. Signed database integration with Broker/Aegis and release provenance remain pending.
