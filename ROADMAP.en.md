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
| 0.7.7 | Cooperative Pilot | Local regression passed; physical pilot pending. |
| 0.7.8 | Adversarial Qualification | Faults, saturation, false origins, replay, closed inventory, recovery and navigation. |
| 0.7.9 | Immunity Profile | Genome: declared, observed and validated identity; inventory and essential assets. |
| 0.8.0 | Native Aegis | Rust decisions, authenticated local authority and defensive contracts. |
| 0.8.1 | Anticipation | Exposure and vulnerabilities matched to local inventory; verifiable recommendations. |
| 0.8.2 | Web Immunity | PHP/API adapter in owned lab, shadow mode and authorization before sensitive operations. |
| 0.8.3 | Universal SDK | Decision/enforcement points and cross-language conformance vectors. |
| 0.8.4 | Vaccine & Memory | Signed knowledge, expiry, quarantine, validated learning and rollback. |
| 0.8.5 | Independent Review | Independent review, signed distribution and public evidence. |
| 0.8.6 | Homeostasis | Intervention bounds and independent continuity and recovery verification. |
| 0.8.7 | Synapse Federation | Opt-in cooperation, revocation and cross-domain poisoning resistance. |
| 0.8.8 | Server & Cloud | Physical Linux, servers, containers and microservices. |
| 0.8.9 | Accessible Immunity | Verifiable installation, essential/professional UI and human testing. |
| 0.9.0 | Governed Autonomy | Bounded, reversible, measurable local autonomy per qualified profile. |
| 0.9.5 | Embedded Profiles | Physically validated Gateway and Embedded profiles by architecture. |
| 1.0.0 | Universal Immunity | Stable specification and SDK; qualified profiles only. |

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
0.7.5 locally qualified (82 Windows, 78 WSL 2; 60 vectors each). Adds bounded aggregate evidence, Python-to-Rust event bridge, restricted Wazuh/CrowdSec imports and unsigned ODP serialization. 98/94 Rust tests and 219 Python passed locally; 60 vectors retained. [Guide](INTEROP.en.md). Native Rust security event collection, independent recovery, native GUI, standardized mappings, authenticated transport and physical edge validation remain gates. No market superiority established.

## Universal immunity direction
**Strategic direction approved on 2026-12-17:** universality through contracts, prevention through control points and governed adaptation. UIM/SID is an embeddable complementary layer, not another antivirus, WAF or EDR. Purpose governs implementation: replace components when necessary while preserving evidence, contracts, brand and history. No superiority or novelty claims without proof.

Prevention starts before exploitation through exposure identification and before an operation takes effect through authorized mediation. Anomalies, estimated risk and remote reports confer no authority. DEE/DAL/DRR bind evidence, authorization, bounded intervention and independent recovery. Learn in shadow mode, distinguish declared/observed/validated identity, and forbid automatic promotion of unverified behavior. Knowledge updates are signed, versioned, bounded, expiring data and policies with quarantine, rollback/freeze protection; no arbitrary code execution. Local operation continues offline with explicit degraded coverage. Do not replace authentication, backups, patches or existing controls.

Rust remains the core target; Python remains reference until parity. No mandatory cloud or LLM. Official logo assets/logo.webp, no redesign. Proposed functional names do not imply implementation.

### Twelve functional responsibilities
| Function | Responsibility |
|---|---|
| Sentinel | Observation and explicit coverage. |
| Genome | Identity, inventory, dependencies and legitimate behavior. |
| Anticipation | Exposure and preventive assessment. |
| Memory | Bounded, validated, reversible knowledge. |
| Aegis | Contextual decisions and local authority. |
| Shield | Authorized, bounded and reversible execution. |
| Homeostasis | Continuity and prevention of excessive responses. |
| Recovery | Independently verified restoration. |
| Synapse | Cooperation without remote authority. |
| Vaccine | Authenticated knowledge updates. |
| Integrity | Provenance, integrity and least privilege. |
| Mirage | Defensive research in owned isolated labs. |

### Planned profiles
| Profile | Scope |
|---|---|
| Native | Personal computers; Windows/Linux/macOS adapters. |
| Server | Services, authentication, integrity and dependencies. |
| Web | Websites, APIs and middleware; PHP without root or SSH where applicable. |
| SDK | Sensitive operations integrated by the developer. |
| Cloud | Containers, workloads and microservices. |
| Gateway | Observable network traffic and controls. |
| Embedded | Manufacturer-authorized, resource-bounded integration. |
| Agent | Governance of AI agent tools and operations. |

Each profile requires its own authorization, adaptation, coverage and qualification. Gateway does not imply visibility into encrypted content; shared-hosting Web does not monitor the whole server; Embedded does not imply universal firmware.

### Proof gates
Measure prevention before effect, false positives/negatives with denominators, p50/p95/p99 latency, CPU, peak RSS, event loss, availability and independently observed recovery. Measure learning contamination, expiry and update rollback. Human tasks for installation, diagnostics, alerts, cooperation and revocation; record time, completion, errors and help. Compare solutions using equivalent workloads, hardware, configuration and coverage. Advance by evidence, not version numbers. 0.7.8 prioritizes adversarial faults, a persistent platform-aware menu, official brand and outstanding 0.7.7 physical gate.

### 0.7.7 local evidence
0.7.7, commit 4eec8df7266d0cdc9e723fed05b7d895e8e5623b7e823fe6aaa4116514485c5c: local logs dated 2026-12-17 record 228/228 Python Windows without skips, 98/98 Rust Windows and 94/94 Rust WSL 2 (420 test executions, not 420 distinct tests). Real mutual TLS on loopback with accepted synthetic report; startup menu displayed on both environments, invalid Linux input rejected. Windows release build 2.11 s. Independent physical pilot, visual GUI test, human usability evaluation, official signing and production efficacy remain pending.
