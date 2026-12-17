<div align="center">

<img src="assets/logo.webp" width="400" alt="UIM/SID 00111111">

# UIM / SID

**Universal Immunity Module · Sistema Imunológico Digital**

*Questionar. Verificar. Proteger.*

[Site oficial](https://eusourmr.github.io/uim-sid/) · [English](README.en.md) · [Instalação](INSTALL.md) · [Apache 2.0](LICENSE)

**0.7.6 — Interoperability (main)** | [**0.7.7 — Cooperative Pilot (candidata)**](https://github.com/eusourmr/uim-sid/pull/1)

</div>

Uma arquitetura aberta de imunidade digital, concebida para antecipar riscos, preservar operações legítimas, adaptar conhecimento e cooperar — frugal, local por padrão e independente nas decisões.

> Projeto experimental. Defesa de aplicação em laboratório próprio; sem bloqueio do sistema operacional. 0.7.1 original: 205 testes Python, 8 Rust e 18 cenários equivalentes aprovados localmente. 0.7.2: 205 Python, 24 Rust e 40 vetores aprovados no Windows local. 0.7.3: 38 Rust aprovados em Linux WSL 2. 0.7.4: 65 Rust e 57 vetores aprovados em cada Windows/WSL 2. 0.7.5: 82 Rust Windows, 78 WSL 2, 60 vetores cada, aprovados. 0.7.6: 98/94 Rust e 219 Python aprovados localmente. 0.7.7 candidata: 228 Python, 98 Rust Windows e 94 Rust WSL 2 aprovados localmente; piloto físico pendente. Rust inicia a migração do núcleo, não substitui o agente Python.

## Visão estratégica

**Não apenas detectar ameaças: reduzir as condições que permitem causar danos.** A arquitetura pretende integrar prevenção, aprendizagem governada, cooperação e recuperação, sem substituir controles existentes.

Perfis planejados: Native, Server, Web, SDK, Cloud, Gateway, Embedded, Agent. Veja responsabilidades, limites e gates no [roadmap](ROADMAP.md).

## Arquitetura

- **Native:** Observador Windows e Broker experimentais; núcleo portátil.
- **Gateway:** Adaptadores de rede planejados para equipamentos fechados.
- **Embedded:** Integração futura com fabricantes e plataformas limitadas.

## Transição nativa

Rust é o destino do núcleo operacional; Python permanece como referência e agente atual. Veja [conformidade nativa](NATIVE.md).

## Capacidades atuais

- **Observação:** Sensores Windows, cobertura explícita e perfil TCP agregado.
- **Confiança:** Ed25519 opcional, revogação local e TLS 1.3 mútuo.
- **Continuidade:** Fila assinada persistente, expiração e tentativa explícita.
- **Aegis:** Correlação conservadora, investigação e contenção simulada.
- **Defesa seletiva:** Recusa temporária de aplicação, autorização explícita e reversão em laboratório isolado.
- **Controle:** Painel nativo bilíngue, histórico limitado e parada cooperativa.
- **Frugalidade:** Núcleo independente de interface, criptografia opcional e limites de recursos.

## Experimente localmente.

```powershell
cd "$HOME\Desktop\UIM-SID"
git pull --ff-only origin main
py -3 -B core/doctor.py --self-test --require-trust
.\windows\control.cmd
```

Python, Git e PowerShell comum. Para homologação completa, instale a dependência opcional conforme o guia. Não eleve código sem verificar sua procedência. * 27,17 MiB em uma amostra do observador 0.6.5; não é garantia de consumo máximo.

A candidata 0.7.7 tem menu guiado. [Guia de teste da candidata](https://github.com/eusourmr/uim-sid/blob/release/0.7.7-cooperative-pilot/PILOT.md). Não confundir com a versão disponível na main.

## Documentação

- [Manifesto](MANIFESTO.md)
- [Proposta e ameaças](PROPOSAL.md)
- [Instalação](INSTALL.md)
- [Aegis / Emergência](EMERGENCY.md)
- [Cooperação](COOPERATIVE.md)
- [Correlação](CORRELATION.md)
- [Identidade e confiança](TRUST.md)
- [Transporte TLS](TRANSPORT.md)
- [Central de controle](CONTROL.md)
- [Resiliência](RESILIENCE.md)
- [Continuidade](CONTINUITY.md)
- [Procedência de publicações](PROVENANCE.md)
- [Defesa seletiva](SELECTIVE.md)
- [Fundamentos nativos Rust](NATIVE.md)
- [Especificação ODP](PROTOCOL.md)
- [Modelo de ameaças](THREAT-MODEL.md)
- [Portabilidade nativa e WSL 2](PORTABILITY.md)
- [Comportamento e confiança](BEHAVIOR.md)
- [Posicionamento estratégico](POSITIONING.md)
- [Perfil de borda](EDGE.md)
- [Interoperabilidade](INTEROP.md)
- [Roadmap estratégico](ROADMAP.md)
- [Histórico de versões](CHANGELOG.md)
- [Política de idiomas](LANGUAGES.md)
- [Licença Apache 2.0](LICENSE)

## Roadmap

- **0.5.1:** Broker operacional experimental
- **0.6.1:** Correlação e memória
- **0.6.2:** Identidade Ed25519
- **0.6.3:** TLS mútuo em loopback
- **0.6.5:** Painel resiliente · 149 testes locais
- **0.6.6:** Continuidade cooperativa · testes locais aprovados
- **0.6.7:** Ferramentas de assinatura de manifesto · testes locais aprovados
- **0.7.0:** Defesa seletiva de aplicação em laboratório loopback · testes locais aprovados
- **0.7.1:** Fundamentos de governança nativa Rust · testes locais aprovados
- **0.7.2:** Open Defensive Protocol · perfil de laboratório homologado localmente
- **0.7.3:** Native Portability · métricas Linux WSL 2 homologadas; Windows a validar
- **0.7.4:** Behavior & Trust · comportamento e limites de pares homologados localmente
- **0.7.5:** Edge Immunity · perfil de borda homologado localmente Windows/WSL 2
- **0.7.6:** Interoperability · homologada localmente
- **0.7.7:** Cooperative Pilot — Regressão local aprovada; piloto físico pendente.
- **0.7.8:** Adversarial Qualification — Falhas, saturação, origem falsa, replay, integridade fechada, recuperação e navegação.
- **0.7.9:** Immunity Profile — Genome: identidade declarada, observada e validada; inventário e ativos essenciais.
- **0.8.0:** Native Aegis — Decisão Rust, autoridade local autenticada e contratos defensivos.
- **0.8.1:** Anticipation — Exposição e vulnerabilidades aplicáveis ao inventário local; recomendações verificáveis.
- **0.8.2:** Web Immunity — Adaptador PHP/API em laboratório próprio, modo sombra e autorização antes de operação sensível.
- **0.8.3:** Universal SDK — Pontos de decisão/execução e vetores de conformidade entre linguagens.
- **0.8.4:** Vaccine & Memory — Conhecimento assinado, validade, quarentena, aprendizagem validada e reversão.
- **0.8.5:** Independent Review — Revisão externa, distribuição assinada e evidências públicas.
- **0.8.6:** Homeostasis — Limites de intervenção e verificação independente da continuidade e recuperação.
- **0.8.7:** Synapse Federation — Cooperação opt-in, revogação e resistência a envenenamento entre domínios.
- **0.8.8:** Server & Cloud — Linux físico, servidores, containers e microsserviços.
- **0.8.9:** Accessible Immunity — Instalação verificável, interface essencial/profissional e testes humanos.
- **0.9.0:** Governed Autonomy — Autonomia local restrita, reversível e mensurável, por perfil qualificado.
- **0.9.5:** Embedded Profiles — Gateway e Embedded com validação física por arquitetura.
- **1.0.0:** Universal Immunity — Especificação e SDK estáveis; somente perfis qualificados.

[Roadmap estratégico detalhado e critérios de avanço](ROADMAP.md).

As etapas futuras dependem de qualificação técnica. Não há certificação ou promessa de imunidade universal.

## 00111111

00111111 representa o ponto de interrogação em ASCII: decimal 63, hexadecimal 3F. Questionar antes de confiar é a essência do projeto. A imunidade é coletiva. A decisão é local. Autenticidade não é veracidade. Evidências remotas nunca autorizam intervenção automática.

Ricardo Rocha · 2026 · Apache 2.0
