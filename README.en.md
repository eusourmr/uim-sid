# UIM / SID

English | [Português (Brasil)](README.md)

**Universal Immunity Module — Sistema Imunológico Digital**

<img src="shield.svg" width="160" alt="UIM/SID shield 00111111">

**00111111 — Question. Verify. Protect.**  
Questionar. Verificar. Proteger.

An open architecture initiative for frugal, local and cooperative digital defense. A portable logical core with native, gateway and firmware adapters complements existing security controls.

## Status

v0.6.6 — experimental observation-only core. No automatic blocking, production validation or guarantee of universal protection.

## Founding documents

- [Manifesto v0.1.0](MANIFESTO.en.md)
- [Public proposal and threat model v0.1.0](PROPOSAL.en.md)
- [Bilingual publication policy](LANGUAGES.md)

## Installation

- [Installation and validation guide](INSTALL.en.md)
- [Core source](core/uim.py) · [Synthetic tests](core/test_uim.py) · [Changelog](CHANGELOG.md)

Windows sensor: [diagnostics](windows/diagnose.ps1), [observation](windows/sensor.ps1) and [policy](policy/default.json). No real blocking.

Native observer: [source](core/observer.py), [Windows APIs](core/windows_native.py), [tests](core/test_v4.py). No privileged IPC or automatic blocking.

Experimental broker: [source](core/broker.py); [containment lab](core/shield_lab.py). No actual blocking, privileged service or authenticated signature.

## Principles

- Local processing and least privilege.
- Auditable policies, resource limits and reversible containment.
- Signed updates, recovery and local validation of authenticated evidence.
- Protection exclusively in authorized environments, without retaliation.

## Identity

The ASCII question mark `?`: decimal 63, hexadecimal 3F, eight-bit binary `00111111`. The shield represents protection; the byte represents verification before trust.

## Roadmap

0.1.0 — Manifesto, public proposal and preliminary threat model.  
0.2 — Linux prototype in observation mode.  
0.3 — Experimental Windows sensor, policies and simulated containment.  
0.4 — Windows adaptive observer, local integrity and diagnostics.
0.5+ — Controlled containment, OpenWrt and authenticated communication, after validation.  
1.0 — Stable specification and SDK, subject to validation.

## Project website

[UIM/SID — GitHub Pages (English)](https://eusourmr.github.io/uim-sid/en.html).

[Apache 2.0](LICENSE) license.

Ricardo Rocha · 2026

Experimental emergency protocol: [UIM Aegis](EMERGENCY.en.md). No real blocking.

[Offline authenticated cooperation 0.6.0](COOPERATIVE.en.md) — experimental, no blocking.

[Operational correlation 0.6.1](CORRELATION.en.md) — observation and review, no enforcement.

[Ed25519 identity and trust 0.6.2](TRUST.en.md) — optional offline module.

[Secure transport 0.6.3](TRANSPORT.en.md) — experimental mutual TLS, no enforcement.

[Control center 0.6.4](CONTROL.en.md) — native interface and opt-in history.

[Resilient Immunity 0.6.5](RESILIENCE.en.md).

[Cooperative continuity 0.6.6](CONTINUITY.en.md).
