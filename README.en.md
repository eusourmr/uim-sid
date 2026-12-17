<div align="center">

<img src="assets/logo.webp" width="400" alt="UIM/SID 00111111">

# UIM / SID

**Universal Immunity Module · Sistema Imunológico Digital**

*Question. Verify. Protect.*

[Website](https://eusourmr.github.io/uim-sid/en.html) · [Português](README.md) · [Installation](INSTALL.en.md) · [Apache 2.0](LICENSE)

**0.7.6 — Interoperability (main)** | [**0.7.7 — Cooperative Pilot (candidate)**](https://github.com/eusourmr/uim-sid/pull/1)

</div>

An open digital immunity architecture designed to anticipate risk, preserve legitimate operations, adapt knowledge and cooperate — frugal, local by default and independent in decisions.

> Experimental project. Application defense in self-owned lab; no OS enforcement. Original 0.7.1: 205 Python tests, 8 Rust tests and 18 matching cases passed locally. 0.7.2: 205 Python, 24 Rust and 40 vectors passed on local Windows. 0.7.3: 38 Rust passed on Linux WSL 2. 0.7.4: 65 Rust and 57 vectors passed on each Windows/WSL 2. 0.7.5: 82 Rust Windows, 78 WSL 2, 60 vectors each, passed. 0.7.6: 98/94 Rust and 219 Python passed locally. 0.7.7 candidate: 228 Python, 98 Rust Windows and 94 Rust WSL 2 passed locally; physical pilot pending. Rust begins core migration, not replacement of the Python agent.

## Strategic vision

**Beyond threat detection: reduce the conditions that enable harm.** The architecture aims to integrate prevention, governed learning, cooperation and recovery without replacing existing controls.

Planned profiles: Native, Server, Web, SDK, Cloud, Gateway, Embedded, Agent. See responsibilities, boundaries and gates in the [roadmap](ROADMAP.en.md).

## Architecture

- **Native:** Experimental Windows observer and Broker; portable core.
- **Gateway:** Planned network adapters for closed devices.
- **Embedded:** Future manufacturer integration on constrained platforms.

## Native transition

Rust is the operational core target; Python remains the reference and current agent. See [native conformance](NATIVE.en.md).

## Current capabilities

- **Observation:** Windows sensors, explicit coverage and aggregate TCP profile.
- **Trust:** Optional Ed25519, local revocation and mutual TLS 1.3.
- **Continuity:** Persistent signed outbox, expiration and explicit retries.
- **Aegis:** Conservative correlation, investigation and simulated containment.
- **Selective defense:** Temporary application refusal, explicit approval and rollback in isolated lab.
- **Control:** Native bilingual dashboard, bounded history and cooperative stop.
- **Frugality:** Core independent of UI, optional crypto and resource bounds.

## Try it locally.

```powershell
cd "$HOME\Desktop\UIM-SID"
git pull --ff-only origin main
py -3 -B core/doctor.py --self-test --require-trust
.\windows\control.cmd
```

Python, Git and ordinary PowerShell. For full qualification install the optional dependency per the guide. Do not elevate code without verifying provenance. * 27.17 MiB in one observer 0.6.5 sample; not a guaranteed maximum.

Candidate 0.7.7 includes a guided startup menu. [Candidate test guide](https://github.com/eusourmr/uim-sid/blob/release/0.7.7-cooperative-pilot/PILOT.en.md). Do not confuse it with the version on main.

## Documentation

- [Manifesto](MANIFESTO.en.md)
- [Proposal and threats](PROPOSAL.en.md)
- [Installation](INSTALL.en.md)
- [Aegis / Emergency](EMERGENCY.en.md)
- [Cooperation](COOPERATIVE.en.md)
- [Correlation](CORRELATION.en.md)
- [Identity and trust](TRUST.en.md)
- [TLS transport](TRANSPORT.en.md)
- [Control center](CONTROL.en.md)
- [Resilience](RESILIENCE.en.md)
- [Continuity](CONTINUITY.en.md)
- [Release provenance](PROVENANCE.en.md)
- [Selective defense](SELECTIVE.en.md)
- [Native Rust foundations](NATIVE.en.md)
- [ODP specification](PROTOCOL.en.md)
- [Threat model](THREAT-MODEL.en.md)
- [Native portability and WSL 2](PORTABILITY.en.md)
- [Behavior & Trust](BEHAVIOR.en.md)
- [Strategic positioning](POSITIONING.en.md)
- [Edge profile](EDGE.en.md)
- [Interoperability](INTEROP.en.md)
- [Strategic roadmap](ROADMAP.en.md)
- [Changelog](CHANGELOG.md)
- [Language policy](LANGUAGES.md)
- [Apache 2.0 license](LICENSE)

## Roadmap

- **0.5.1:** Experimental operational Broker
- **0.6.1:** Correlation and memory
- **0.6.2:** Ed25519 identity
- **0.6.3:** Mutual TLS on loopback
- **0.6.5:** Resilient dashboard · 149 local tests
- **0.6.6:** Cooperative continuity · local tests passed
- **0.6.7:** Release manifest signing tools · local tests passed
- **0.7.0:** Selective application defense in loopback lab · local tests passed
- **0.7.1:** Rust native governance foundations · local tests passed
- **0.7.2:** Open Defensive Protocol · lab profile locally qualified
- **0.7.3:** Native Portability · Linux WSL 2 metrics qualified; Windows pending
- **0.7.4:** Behavior & Trust · bounded behavior and peer limits locally qualified
- **0.7.5:** Edge Immunity · edge profile locally qualified Windows/WSL 2
- **0.7.6:** Interoperability · locally qualified
- **0.7.7:** Cooperative Pilot — Local regression passed; physical pilot pending.
- **0.7.8:** Adversarial Qualification — Faults, saturation, false origins, replay, closed inventory, recovery and navigation.
- **0.7.9:** Immunity Profile — Genome: declared, observed and validated identity; inventory and essential assets.
- **0.8.0:** Native Aegis — Rust decisions, authenticated local authority and defensive contracts.
- **0.8.1:** Anticipation — Exposure and vulnerabilities matched to local inventory; verifiable recommendations.
- **0.8.2:** Web Immunity — PHP/API adapter in owned lab, shadow mode and authorization before sensitive operations.
- **0.8.3:** Universal SDK — Decision/enforcement points and cross-language conformance vectors.
- **0.8.4:** Vaccine & Memory — Signed knowledge, expiry, quarantine, validated learning and rollback.
- **0.8.5:** Independent Review — Independent review, signed distribution and public evidence.
- **0.8.6:** Homeostasis — Intervention bounds and independent continuity and recovery verification.
- **0.8.7:** Synapse Federation — Opt-in cooperation, revocation and cross-domain poisoning resistance.
- **0.8.8:** Server & Cloud — Physical Linux, servers, containers and microservices.
- **0.8.9:** Accessible Immunity — Verifiable installation, essential/professional UI and human testing.
- **0.9.0:** Governed Autonomy — Bounded, reversible, measurable local autonomy per qualified profile.
- **0.9.5:** Embedded Profiles — Physically validated Gateway and Embedded profiles by architecture.
- **1.0.0:** Universal Immunity — Stable specification and SDK; qualified profiles only.

[Detailed strategic roadmap and release gates](ROADMAP.en.md).

Future stages depend on technical qualification. No certification or universal immunity promise.

## 00111111

00111111 is the ASCII question mark: decimal 63, hexadecimal 3F. Questioning before trusting is the essence of the project. Immunity is collective. Decisions are local. Authenticity is not truth. Remote evidence never authorizes automatic enforcement.

Ricardo Rocha · 2026 · Apache 2.0
