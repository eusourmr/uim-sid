# UIM/SID 0.6.7 — Trusted Distribution
[Português (Brasil)](PROVENANCE.md)

Ed25519-signed release manifest with a domain separate from evidence, SHA-256 per file, fixed inventory of 75 files including code, tests, documentation and branding. CRLF normalized to LF only for known text files; binaries compared byte for byte. Verification requires independently confirmed public fingerprint and operator-selected minimum version. Missing, modified or linked files are rejected. Does not verify extra files, Python environment, dependencies, ancestor directories, concurrent modification or installation permissions; not system attestation.

## Qualification
```powershell
cd "$HOME\Desktop\UIM-SID"
py -3 -B core/doctor.py --self-test --require-trust
```
177 expected tests. Lab uses temporary key and synthetic files, not official signing.

## Maintainer publication
In a trusted isolated environment, after reviewing the release, generate a separate publication key in a private directory outside the repository. Do not reuse device keys, send private key/passphrase in chat or commit the key. Use an independently obtained and previously authenticated verifier; running a verifier from the suspect package does not establish provenance.
```powershell
py -3 -B core/provenance.py keygen --directory NEW_PRIVATE_DIRECTORY
py -3 -B core/provenance.py sign --root REVIEWED_ROOT --version 0.6.7 --private PRIVATE_KEY --out NEW_MANIFEST
py -3 -B core/provenance.py verify --root ROOT_TO_CHECK --manifest MANIFEST --public PUBLIC_KEY --expected VERIFIED_FINGERPRINT --minimum 0.6.7
```
Replace placeholders. Publish only signed manifest and public key; communicate fingerprint via independent channel. Minimum version is a local choice, not persistent rollback protection. No official pinned key, signed official release, installer, automatic update or elevation authorized by signature. Verify dependencies and protected installation separately. Prior CI failed at commit checkout before running tests. Matrix now avoids canceling other jobs on one failure.
