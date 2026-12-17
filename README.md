<div align="center">

<img src="assets/logo.webp" width="400" alt="UIM/SID 00111111">

# UIM / SID

**Universal Immunity Module · Sistema Imunológico Digital**

*Questionar. Verificar. Proteger.*

[Site oficial](https://eusourmr.github.io/uim-sid/) · [English](README.en.md) · [Instalação](INSTALL.md) · [Apache 2.0](LICENSE)

**0.7.7 — Cooperative Pilot (candidate)** | **0.7.6: 219 Python · 98/94 Rust**

</div>

Um sistema imunológico digital concebido para perceber, verificar e cooperar — frugal nos recursos, local por padrão, independente nas decisões.

> Projeto experimental. Defesa de aplicação em laboratório próprio; sem bloqueio do sistema operacional. 0.7.1 original: 205 testes Python, 8 Rust e 18 cenários equivalentes aprovados localmente. 0.7.2: 205 Python, 24 Rust e 40 vetores aprovados no Windows local. 0.7.3: 38 Rust aprovados em Linux WSL 2. 0.7.4: 65 Rust e 57 vetores aprovados em cada Windows/WSL 2. 0.7.5: 82 Rust Windows, 78 WSL 2, 60 vetores cada, aprovados. 0.7.6: 98/94 Rust e 219 Python aprovados localmente. 0.7.7 candidata; piloto físico e regressão pendentes. Rust inicia a migração do núcleo, não substitui o agente Python.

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
- **0.7.7:** Cooperative Pilot
- **0.7.8:** Adversarial Qualification
- **0.8.0:** Native Aegis
- **0.8.5:** Independent Review
- **0.9.0:** Governed Autonomy
- **0.9.5:** Embedded Profiles
- **1.0.0:** Universal Immunity

[Roadmap estratégico detalhado e critérios de avanço](ROADMAP.md).

As etapas futuras dependem de qualificação técnica. Não há certificação ou promessa de imunidade universal.

## 00111111

00111111 representa o ponto de interrogação em ASCII: decimal 63, hexadecimal 3F. Questionar antes de confiar é a essência do projeto. A imunidade é coletiva. A decisão é local. Autenticidade não é veracidade. Evidências remotas nunca autorizam intervenção automática.

Ricardo Rocha · 2026 · Apache 2.0

## Início guiado 0.7.7
Abra `windows/welcome.cmd` ou `python3 -B core/welcome.py`. [Guia do piloto e limites](PILOT.md). Candidata experimental, sem instalador assinado.
