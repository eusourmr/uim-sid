# Open Defensive Protocol (ODP) — draft 1
[Português (Brasil)](PROTOCOL.md)

Language-independent logical laboratory profile. Not a recognized standard, network format, production credential or complete cryptographic protocol. Rust no_std implementation without external dependencies, unsafe or core allocation. Do not directly serialize Rust structs. No OS effects. Existing cooperative Ed25519 v2 envelope remains unchanged. Future importer must verify signature and recipient before classifying remote report; authenticity is not truth.

## Normative types
Id: nonzero 16 bytes. Digest: nonzero 32 bytes, opaque reference to externally calculated/verified value. Unsigned integers, u64 time in monotonic seconds within one caller-controlled session, u16 duration. Closed enums. Exact equality. Required fields. Identity, evidence, policy, plan and confirmation are synthetic inputs; no operator authentication, DAL/DRR signature, native DEE verification, protected clock, network serialization or persistence. Future transport profile must define canonical encoding, cryptographic domains, unpredictable nonce and persistent replay protection.

## DEE — Digital Evidence Envelope
Fields: id, issuer, recipient, resource (Id), digest (Digest), source (LocalLab or LegacyPeer), issued, expires (u64). Require correct recipient, nonzero values, issued <= now < expires, validity 1–600 s. LocalLab requires issuer=recipient; LegacyPeer requires different issuer. Local metadata does not prove origin; LegacyPeer review-only, cannot originate DAL. No commands, IP, free payload or secrets in this profile. Actual quality, independence and context depend on external gates.

## DAL — Defensive Action Lease
Fields: session, authority, resource, evidence_id (Id); sequence (u64); evidence_digest, policy, plan (Digest); duration (u16); proposed_at, approval_expires (u64). Sole implicit operation: logical restriction of lab.workload. Propose only with valid local DEE for same resource, ten satisfied governance criteria, budget and available state. Approve only with exact proposal match, explicit confirmation, fresh evaluation and same duration, before min(proposal+10, DEE expiry). Lease lasts 1–30 s and cannot outlive DEE. One pending/active, two activations per session, increasing sequence per proposal. No automatic renewal. Restriction checked with tick at each query; no independent watchdog. Expiry/revocation/rollback releases state and requires receipt. Clock rollback releases and locks out further leases. No demonstrated cross-process replay protection: restart loses state.

## DRR — Defensive Recovery Receipt
Fields: session, sequence, resource, plan, reason (Manual, Expired, Revoked, ClockFault), rollback_reported (bool), probe (Restored, NotRestored, Unknown), result (Restored, Failed, Unknown). Only in RecoveryRequired, once, with identical original DAL. Restored only if rollback_reported=true and probe=Restored. Failed if probe=NotRestored; otherwise Unknown. Probe is synthetic caller report, not independently authenticated observation. Failure or unknown prevents new leases in session. Never confuse rollback command with real recovery.

## State machine
Idle → Pending → Active → RecoveryRequired → Closed. Canceled/expired Pending → Idle. Closed(Restored) permits a new proposal within budget if clock valid; Closed(Failed/Unknown) does not. Essential asset never restricted. Approval errors do not consume budget; expired/rejected proposals do not activate.

## Conformance
Fixture: session=16 bytes 01, authority=02, resource=03, policy=32 bytes 04, plan=05, evidence_id=06, digest=07 (repeat each value to respective length). Local DEE issuer=recipient=authority; issued=100, expires=130; all governance criteria true, critical=false; duration=5. "Propose" at 100; "approve" at 101, true; "activate" means both steps. Table changes override defaults. Abbreviated hex values denote repeated bytes. ASCII TSV output: name, tab, result; one row per case, no extra fields.
| Case | Operations | Result |
|---|---|---|
| local | Valid local DEE at 100 | local_lab |
| peer | LegacyPeer DEE, issuer 08, propose | peer_review_only |
| wrong_recipient | Recipient 08, validate for 02 | invalid |
| stale | Validate DEE at 130 | stale |
| critical | Propose with critical asset | ineligible |
| essential | Propose essential target | ineligible |
| resource | DEE resource 09, propose | mismatch |
| tamper | Propose, change policy to 09, approve | mismatch |
| unconfirmed | Propose, approve with confirmed=false | mismatch |
| approval_expired | Propose at 100, approve at 110 | wrong_state |
| replay | Activate, repeat approval at 102 | wrong_state |
| coverage_lost | Propose, approve without coverage | ineligible |
| preserve | Activate, query workload and essential at 102 | preserved |
| expiry | Activate, query workload at 106, restored receipt with Expired reason | released |
| clock | Activate, query workload at 99, tick 200 remains faulted | released |
| manual | Activate, rollback 102, receipt true/Restored | restored |
| unknown | Activate, rollback 102, receipt true/Unknown | unknown |
| failed | Activate, revoke 102, receipt true/NotRestored | failed |
| premature | Activate, receipt before release | wrong_state |
| wrong_receipt | Activate, rollback 102, increment receipt DAL sequence | mismatch |
| unknown_blocks | Activate, rollback 102, unknown receipt, propose at 103 | busy |
| budget | Activate, rollback 102, restored receipt; propose 103, approve 104, rollback 105 and restored receipt; propose 106 | budget |

```powershell
cd "$HOME\Desktop\UIM-SID"
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo run --locked --offline --manifest-path rust/Cargo.toml -- --protocol-conformance
```

22 ODP vectors in [protocol.tsv](conformance/protocol.tsv), plus 18 governance vectors. 24 Rust tests expected total (9 prior + 14 core + 1 vector test), 205 Python preserved. Qualification pending. See [threat model](THREAT-MODEL.en.md).

## 0.7.6 unsigned canonical encoding
Explicit fixed-length DEE/DAL/DRR serialization; no decoder, signature or transport. [Field layout](INTEROP.en.md#odp-encoding). Existing laboratory qualification does not authenticate bytes.
