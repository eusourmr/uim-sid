<div align="center">

<img src="assets/logo.webp" width="400" alt="UIM/SID 00111111">

# UIM / SID

**Universal Immunity Module · Sistema Imunológico Digital**

*Questionar. Verificar. Proteger.*

[Site oficial](https://eusourmr.github.io/uim-sid/) · [English](README.en.md) · [Instalação](INSTALL.md) · [Apache 2.0](LICENSE)

**0.7.1 — Native Foundations** | **197 testes Python locais aprovados na 0.7.0**

</div>

Um sistema imunológico digital concebido para perceber, verificar e cooperar — frugal nos recursos, local por padrão, independente nas decisões.

> Projeto experimental. Defesa de aplicação em laboratório próprio; sem bloqueio do sistema operacional. 205 testes Python e 8 Rust previstos para 0.7.1; homologação pendente. Rust inicia a migração do núcleo, não substitui o agente Python.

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
- **0.7.1:** Fundamentos de governança nativa Rust · a validar
- **0.8:** Emergência digital
- **0.9:** Autonomia governada
- **1.0:** Especificação universal validada

As etapas futuras dependem de qualificação técnica. Não há certificação ou promessa de imunidade universal.

## 00111111

00111111 representa o ponto de interrogação em ASCII: decimal 63, hexadecimal 3F. Questionar antes de confiar é a essência do projeto. A imunidade é coletiva. A decisão é local. Autenticidade não é veracidade. Evidências remotas nunca autorizam intervenção automática.

Ricardo Rocha · 2026 · Apache 2.0
