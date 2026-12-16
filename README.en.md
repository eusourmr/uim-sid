<div align="center">

<img src="assets/logo.webp" width="400" alt="UIM/SID 00111111">

# UIM / SID

**Universal Immunity Module · Sistema Imunológico Digital**

*Question. Verify. Protect.*

[Website](https://eusourmr.github.io/uim-sid/en.html) · [Português](README.md) · [Installation](INSTALL.en.md) · [Apache 2.0](LICENSE)

**0.7.0 — Selective Defense** | **177 local tests passed in 0.6.7**

</div>

A digital immune system designed to perceive, verify and cooperate — frugal in resources, local by default, independent in decisions.

> Experimental project. Application defense in self-owned lab; no OS enforcement. 197 expected tests for 0.7.0; qualification pending.

## Architecture

- **Native:** Experimental Windows observer and Broker; portable core.
- **Gateway:** Planned network adapters for closed devices.
- **Embedded:** Future manufacturer integration on constrained platforms.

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
- **0.7.0:** Selective application defense in loopback lab · pending qualification
- **0.8:** Digital emergency
- **0.9:** Governed autonomy
- **1.0:** Validated universal specification

Future stages depend on technical qualification. No certification or universal immunity promise.

## 00111111

00111111 is the ASCII question mark: decimal 63, hexadecimal 3F. Questioning before trusting is the essence of the project. Immunity is collective. Decisions are local. Authenticity is not truth. Remote evidence never authorizes automatic enforcement.

Ricardo Rocha · 2026 · Apache 2.0
