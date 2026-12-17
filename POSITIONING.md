# Posicionamento estratégico — evidências antes de alegações
[English](POSITIONING.en.md)

Wazuh já suporta respostas temporárias e reversão; CrowdSec já suporta detecção comportamental, cenários leaky-bucket, decisões distribuídas e execução; CACAO define playbooks estruturados. Essas capacidades não são invenções do UIM. A hipótese diferencial do UIM é uma fronteira de autoridade local portátil que vincule ação limitada, evidência e recuperação verificada separadamente, sem delegar autoridade a pares. Não há comprovação de liderança, ineditismo ou superioridade de produção.

| Frente | Evidência atual | Gate de comprovação |
|---|---|---|
| DAL/DEE/DRR | Especificação e perfil lógico homologados 0.7.2; ainda sem credencial de produção. | Codificação canônica, assinaturas, autorização local autenticada, revogação e replay durável. |
| Recovery | Recibo lógico distingue falha e desconhecido. | Sonda independente de disponibilidade, watchdog, reinício e falha de energia. |
| Behavior | Motor limitado e replay local 0.7.4, limiares experimentais. | Corpus benigno e adversarial, precisão/recall, falsos positivos, latência, sensores reais. |
| Trust | Quotas lógicas e revogação em memória; Ed25519/TLS Python preservados. | Integrar autenticação, quotas de taxa, diversidade de origem e teste de envenenamento. |
| Edge | WSL 2 x64 validado 0.7.3; RSS pico 2.40 MiB, sampler parcial. | OpenWrt físico, ARM64, consumo de carga equivalente, latência e disponibilidade. |
| Interoperability | Mapeamentos propostos, nenhuma integração certificada. | Adapter Wazuh/CrowdSec, eventos OCSF/Sigma e inteligência STIX/TAXII, CACAO. |
| Mirage | Pesquisa prevista, sem execução. | Laboratório próprio isolado, medir atraso e falso positivo; sem retaliação. |
| Assurance | Testes locais; inventário não é assinatura oficial. | Inventário fechado, distribuição assinada, revisão independente, piloto autorizado. |

## Documentação de referência e avaliação
Comparar cargas idênticas, não amostradores parciais com agentes completos. Publicar falsos positivos, recall, latência, pico de memória, recuperação verificada, impacto de envenenamento, disponibilidade e escopo não suportado. Não classificar sem medições. Sem avaliação externa ainda.

- Wazuh: https://documentation.wazuh.com/current/user-manual/capabilities/active-response/types-of-active-response.html
- CrowdSec: https://docs.crowdsec.net/docs/log_processor/scenarios/intro/
- CrowdSec: https://docs.crowdsec.net/docs/concepts/
- OASIS CACAO: https://www.oasis-open.org/tc-cacao/

## Atualização 0.7.5
0.7.4 aprovada em 65 testes e 57 vetores em cada ambiente Windows e WSL 2. [Perfil de borda](EDGE.md) acrescenta quotas de admissão por janela fixa em memória e benchmark sintético limitado; não é limitação autenticada de taxa ou validação física de roteador. Linha de base Windows recebe TCP quando disponível. Superioridade de mercado não comprovada.

## 0.7.6 — Interoperability
0.7.5 homologada localmente (82 Windows, 78 WSL 2; 60 vetores cada). Agregação limitada de evidências, ponte Python→Rust, importação restrita Wazuh/CrowdSec e serialização ODP sem assinatura. 98/94 testes Rust e 219 Python previstos; 60 vetores preservados. [Guia](INTEROP.md). Coleta de segurança integralmente Rust, recuperação independente, GUI nativa, mapeamentos padronizados, transporte autenticado e validação física de borda continuam gates. Superioridade de mercado não comprovada.
