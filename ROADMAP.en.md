# UIM/SID strategic roadmap
[Português (Brasil)](ROADMAP.md)

## Institutional direction
UIM/SID is an open distributed digital immunity architecture intended to govern, constrain, verify and reverse defensive interventions, integrating local and cooperative evidence without transferring authority over the protected device to third parties. UIM denotes specification and governance; SID the reference implementation and adapters. These are aspects of one project, not separate products. Rust is the intended operational core; Python remains the lab, reference and current agent until replacement is qualified.

## Starting evidence
0.7.1, commit 3632458: on 2026-12-16, local Windows log recorded 205/205 Python tests, 8/8 Rust, 18/18 matching cases and a 1.27 s release build. This establishes only the tested cases and platform. Console revision is later and needs new tests. No official signature, qualified OS defense, working firmware or independent audit.

## Proposed contracts
- **DAL — Defensive Action Lease:** local authorization bound to identity, resource, operation, policy, evidence, duration, budget, nonce and recovery plan. Eligibility is not authorization. Revocation, expiry, critical asset protection and replay control are mandatory.
- **DEE — Digital Evidence Envelope:** provenance, authorship, context, quality, validity, privacy, scope and authenticity; remote reports establish neither truth nor authority. Compatibility with existing v2 envelope must be explicitly defined.
- **DRR — Defensive Recovery Receipt:** evidence of attempted rollback and independent verification of operational restoration, including unknown or failed outcomes. Never declare recovery merely because a command was issued.

Proposed names, not recognized standards. Language-independent interoperable specifications with versioning, canonical fields, bounds, state machines, positive/negative vectors and conformance criteria. Compare with existing practices and standards without claiming novelty.

## Stages and advancement criteria
| Version | Milestone | Delivery / gate |
|---|---|---|
| 0.7.2 | Open Defensive Protocol | DAL, DEE and DRR: versioned contracts, language-independent specification, Rust lease/recovery lifecycle, conformance vectors, public threat model. |
| 0.7.3 | Native Portability | Linux x64 and ARM64 first; read-only sensors, bounds and equivalence. Preserve Windows. |
| 0.7.4 | Behavior & Trust | Distributed behavioral detection, cadence, persistence, changes after refusal, per-peer limits, saturation and poisoning. |
| 0.7.5 | Edge Immunity | Experimental ARM64 OpenWrt; evaluate MIPS and RISC-V, memory and firmware compatibility; no assumed support. |
| 0.7.6 | Interoperability | Wazuh and CrowdSec adapters; Sigma, OCSF, STIX/TAXII and CACAO mappings. Console and separate native UI. |
| 0.7.7 | Cooperative Pilot | Authorized pilot among physical devices in a small community, privacy, revocation and continuity. |
| 0.7.8 | Adversarial Qualification | Differential tests, clock and process faults, independent recovery, extra inventory, spoofed origins, DoS, replay, limits and benchmarks. |
| 0.8.0 | Native Aegis | Rust Aegis core; proportionate escalation, local policies, critical service continuity. |
| 0.8.5 | Independent Review | External review, fixes, signed provenance and protected distribution; publish limitations. |
| 0.9.0 | Governed Autonomy | Autonomy constrained by verifiable leases, budget and independent recovery; OS intervention only in authorized environments after gates. |
| 0.9.5 | Embedded Profiles | Architecture-specific Gateway and Embedded profiles; physical testing, bounds and manufacturer integration. |
| 1.0.0 | Universal Immunity | Stable open specification and qualified Rust implementation for proven profiles; no invulnerability promise. |

## Cross-cutting work

**Detection:** go beyond 5 failures/IP/60 s; bounded windowed counters, distribution, cadence, persistence, correlation, baseline deviations and saturation. Distributed synthetic and benign traffic; measure false positives/negatives, latency and memory. Do not attribute activity to AI based on behavior alone. No LLM dependency.

**Cooperation:** authenticity is not truth; distinguish report quantity from independence, account for spoofed origins and compromised peers, per-peer and global contribution bounds, local validation, revocation and suspension, replay, expiry, broker DoS, queue pressure and safe degradation. No external consensus grants local enforcement authority. Small authorized pilot before expansion.

**Edge:** Linux x64 and ARM64 before expanding Windows; preserve current Windows, experimental OpenWrt ARM64, MIPS evaluation, macOS later, RISC-V and microcontrollers under research. `no_std` does not prove firmware operation. Proposed, unmeasured budgets: 8 MiB native agent, 2 MiB minimal core, 256 KiB embedded profile; compare equivalent profiles and measure actual resources including peaks.

**Mirage:** future research on decoys and simulated services solely on owned resources and isolated labs. No retaliation, propagation or offensive interaction with third parties; ethical and technical review before pilot. Main protection does not depend on deceiving models.

**Interoperability:** integrate rather than replace Wazuh/CrowdSec; Sigma for rules, OCSF for events, STIX/TAXII for intelligence and CACAO for orchestration. Mappings do not establish certified compliance. Imported evidence passes the same local gates.

**Attack surface and distribution:** closed inventory in protected root, verifiable dependencies and toolchain, separate keys, independent verifier, external audit and updated threat model. Reject unexpected inputs; test extra files, links, concurrency, corruption and failures. Current version does not check extra files or prove a trustworthy execution environment.

**Interface:** independent Rust console; separate optional bilingual native GUI, no default elevation. Official navy/cyan visual identity. Python remains until functional parity, target-platform testing and verified resource budgets.

## Universal gates
Contextual evidence, local authority, scope, essential service preservation, proportionality, duration/reversibility, audit and verified recovery. Frugality, local-first, privacy, decentralized cooperation, no retaliation, open source and PT-BR/EN parity. Advancement depends on evidence; versions are neither dates nor guarantees.

## 0.7.2 delivery status
Lab profile and bounded Rust model published: [ODP](PROTOCOL.en.md), [threat model](THREAT-MODEL.en.md). Qualification and authenticated transport profile pending; no OS action.

## 0.7.3 delivery status
0.7.2 locally qualified on Windows: 205 Python, 24 Rust, 40 vectors, console operational. Read-only native metrics published; WSL 2 first Linux qualification environment, physical and cross-platform qualification still pending. [Portability](PORTABILITY.en.md).

## 0.7.4 delivery status
0.7.3 Linux WSL 2 x64 passed 38 tests; native Windows sensor still pending. Behavior and cooperative occupancy limits published in Rust; real network baseline on Linux; event source adapters, authenticated admission and rate limits remain pending. [Behavior](BEHAVIOR.en.md), [competitive proof gates](POSITIONING.en.md). Carry these security gates through OpenWrt and pilot; do not treat stage labels as qualification.

## 0.7.5 — Edge Immunity
0.7.4 qualified locally in Windows and Linux WSL 2 (65 tests each, 57 vectors each). 0.7.5 adds read-only edge profile, Windows TCP, cooperative rate limits and synthetic load; 78 tests expected on Linux/macOS, 82 Windows, 60 vectors. [Edge guide](EDGE.en.md). Current build and physical OpenWrt qualification pending. Authenticated admission, native security events and independent recovery remain gates.

## 0.7.6 — Interoperability
0.7.5 locally qualified (82 Windows, 78 WSL 2; 60 vectors each). Adds bounded aggregate evidence, Python-to-Rust event bridge, restricted Wazuh/CrowdSec imports and unsigned ODP serialization. 98/94 Rust tests and 219 Python expected; 60 vectors retained. [Guide](INTEROP.en.md). Native Rust security event collection, independent recovery, native GUI, standardized mappings, authenticated transport and physical edge validation remain gates. No market superiority established.

## 0.7.7 — Cooperative Pilot (candidate)
0.7.6 locally qualified: 98 Rust Windows, 94 WSL 2, 219 Python, 60 vectors. Guided entry and bounded Python pilot using existing transport. 228 Python tests expected; Rust 98/94 retained as regression targets. Physical pilot, regression and human usability tests pending. [Guide](PILOT.en.md).
