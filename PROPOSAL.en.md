# UIM/SID — Public Proposal v0.1.0
**December 16, 2026 · Initial specification for discussion**

[Português (Brasil)](PROPOSAL.md)

## 1. Problem
Heterogeneous devices have different resources, permissions and security mechanisms. A single agent cannot be installed universally. A common specification for events, policies and responses may facilitate complementary, interoperable defense.

## 2. Working hypothesis
A portable deterministic core, separated from platform-specific sensors and executors, may recognize policy violations and propose local containment at bounded computational cost. This hypothesis must be measured, not assumed.

## 3. Architecture
- Core: deterministic decisions, without enforcement privileges.
- Sensor: normalization of authorized events.
- Profile: explicit, versioned and verifiable policies.
- Shield: independent, minimally scoped executor with rollback.
- Memory: bounded, minimized and auditable records.
- Integrity: verification of policies, binaries and updates.
- Protocol: future authenticated cooperation, optional and subject to local validation.

Deployment modes: Native (local agent), Gateway (external protection of observable traffic), Embedded (manufacturer-authorized integration). Closed devices and firmware compromise are explicit limitations.

## 4. Preliminary threat model
Consider authentication abuse, unauthorized changes, prohibited communication, improper privilege escalation, forged events and alerts, resource exhaustion, update failures and compromise of the agent itself. The core does not assume that sensors, networks or peers are always trustworthy. An attacker controlling the underlying system may prevent reliable observation and enforcement; protection is not absolute.

## 5. Initial event and decision contract
Events contain a schema version, local identifier, origin, type, timestamp, minimized subject and available evidence. Invalid, unknown or incomplete inputs yield an explicit uncertainty outcome; they are not treated as proof of attack. A policy contains its version, scope, rules, permitted actions and limits. A decision records the rule, rationale, policy version and proposed action. Version 0.2 begins exclusively in observation mode; this document authorizes no actual blocking.

## 6. Operational safety
Separate observation, decision and enforcement. Bound queues, memory, frequency and retention. Do not apply containment solely on the basis of third-party alerts or statistical anomalies. Before enabling enforcement, test authorization, expiration, rollback, protection of essential services, recovery and failure behavior. Define an availability policy for each device class. Do not create evasion, covert persistence or retaliation mechanisms.

## 7. Validation
Metrics: resource consumption at rest and under load, p50/p95/p99 latency, false-positive and false-negative rates on labeled datasets, event loss, recovery and impact on legitimate services. Compare against a baseline without the module. Test malformed inputs, saturation, inconsistent clocks, sensor failure, invalid policies and unauthenticated alerts. Publish environments, versions, synthetic data and limitations. Numerical targets will be calibrated in the laboratory, not announced as results.

## 8. Roadmap
- 0.1.0: founding manifesto and proposal.
- 0.2: core and Linux observation tests.
- 0.3: reversible containment in an authorized laboratory.
- 0.4+: OpenWrt, other adapters and cooperative protocol.
- 1.0: stable specification and SDK only after validation.

Rust is an initial candidate, not an irreversible decision. Mandatory cloud dependency: none. Final licensing is pending; publication of the proposal does not grant a software license.

## 9. References
- NIST SP 800-207: https://csrc.nist.gov/pubs/sp/800/207/final
- RFC 8520: https://www.rfc-editor.org/rfc/rfc8520

Architectural references, not certifications or proof of novelty.

## 10. Participation
Contributions, critiques, threat models and reproducible results can be proposed at https://github.com/eusourmr/uim-sid/issues. Do not publish credentials, personal data or sensitive evidence.

**Historical status (0.1.0):** initial proposal predating prototypes. See roadmap and changelog for subsequent evidence.

## 11. Strategic revision — 2026-12-17

The hypothesis now includes a preventive, adaptive, cooperative and frugal layer. Deterministic Rust is the operational target; Python remains reference and agent until parity. DEE (evidence), DAL (bounded authorization) and DRR (verified recovery) connect responsibilities without transferring authority to external sources. Sentinel, Genome, Anticipation, Memory, Aegis, Shield, Homeostasis, Recovery, Synapse, Vaccine, Integrity and Mirage are planned responsibilities, not twelve mandatory processes.

Native, Server, Web, SDK, Cloud, Gateway, Embedded and Agent profiles will be qualified separately. First Web prototype in an owned lab application, shadow mode and explicit authorization points; do not replace business authorization. Shared hosting implies neither a persistent process, root/SSH access nor full coverage. Knowledge updates are data, not arbitrary code, and require provenance validation, expiry, quarantine and rollback protection. Learning never redefines permissions without local validation.

The current roadmap supersedes the historical sequence in section 8. Code licensed Apache 2.0; no demonstrated production efficacy or immunity guarantee. [Current roadmap](ROADMAP.en.md) · [Positioning](POSITIONING.en.md).
