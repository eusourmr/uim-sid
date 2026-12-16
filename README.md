# UIM / SID

[English](README.en.md) | Português (Brasil)

**Universal Immunity Module — Sistema Imunológico Digital**

<img src="shield.svg" width="160" alt="UIM/SID shield 00111111">

**00111111 — Question. Verify. Protect.**  
Questionar. Verificar. Proteger.

An open-source initiative for universal, lightweight, autonomous and collaborative cybersecurity, designed to detect, contain and mitigate threats across diverse devices, networks and systems.

Iniciativa de arquitetura aberta para defesa digital frugal, local e cooperativa. Um núcleo lógico portátil, com adaptadores nativos, gateway e firmware, complementa os controles de segurança existentes.

## Estado / Status

v0.6.6 — núcleo experimental somente de observação. Sem bloqueio automático, validação produtiva ou garantia de proteção universal.

## Documentos fundadores

- [Manifesto v0.1.0](MANIFESTO.md)
- [Proposta pública e modelo de ameaças v0.1.0](PROPOSAL.md)
- [Política de publicação bilíngue](LANGUAGES.md)

## Implantação

- [Guia de instalação e validação](INSTALL.md)
- [Código do núcleo](core/uim.py) · [Testes sintéticos](core/test_uim.py) · [Histórico de versões](CHANGELOG.md)

Sensor Windows: [diagnóstico](windows/diagnose.ps1), [observação](windows/sensor.ps1) e [política](policy/default.json). Sem bloqueio real.

Observador nativo: [código](core/observer.py), [APIs Windows](core/windows_native.py), [testes](core/test_v4.py). Sem IPC privilegiado ou bloqueio automático.

Broker experimental: [código](core/broker.py); [laboratório de contenção](core/shield_lab.py). Sem bloqueio real, serviço privilegiado ou assinatura autenticada.

## Princípios

- Processamento local e privilégio mínimo.
- Políticas auditáveis, limites de recursos e contenção reversível.
- Atualizações assinadas, recuperação e validação local de evidências autenticadas.
- Proteção exclusivamente em ambientes autorizados, sem retaliação.

## Identidade

O ponto de interrogação `?` em ASCII: decimal 63, hexadecimal 3F, binário de oito bits `00111111`. O escudo representa proteção; o byte representa a verificação antes da confiança.

## Roadmap

0.1.0 — Manifesto, proposta pública e modelo preliminar de ameaças.  
0.2 — Protótipo Linux em modo de observação.  
0.3 — Sensor Windows experimental, políticas e contenção simulada.  
0.4 — Observador adaptativo Windows, integridade local e diagnóstico.
0.5+ — Contenção controlada, OpenWrt e comunicação autenticada, após validação.  
1.0 — Especificação e SDK estáveis, condicionados à validação.

## Página do projeto

[UIM/SID — GitHub Pages](https://eusourmr.github.io/uim-sid/).

Licença [Apache 2.0](LICENSE).

Ricardo Rocha · 2026

Protocolo emergencial experimental: [UIM Aegis](EMERGENCY.md). Nenhum bloqueio real.

[Cooperação autenticada offline 0.6.0](COOPERATIVE.md) — experimental, sem bloqueios.

[Correlação operacional 0.6.1](CORRELATION.md) — observação e revisão, sem intervenção.

[Identidade e confiança Ed25519 0.6.2](TRUST.md) — módulo opcional offline.

[Transporte seguro 0.6.3](TRANSPORT.md) — TLS mútuo experimental, sem intervenção.

[Central de controle 0.6.4](CONTROL.md) — interface nativa e histórico voluntário.

[Imunidade resiliente 0.6.5](RESILIENCE.md).

[Continuidade cooperativa 0.6.6](CONTINUITY.md).
