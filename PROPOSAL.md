# UIM/SID — Proposta pública v0.1.0
**16 de dezembro de 2026 · Especificação inicial para discussão**

[English](PROPOSAL.en.md) | Português (Brasil)

## 1. Problema
Equipamentos heterogêneos têm recursos, permissões e mecanismos de segurança distintos. Um agente único não pode ser instalado universalmente. Uma especificação comum de eventos, políticas e respostas pode facilitar defesa complementar e interoperável.

## 2. Hipótese de trabalho
Um núcleo determinístico portátil, separado de sensores e executores específicos, pode reconhecer violações de políticas e propor contenção local com custo computacional limitado. A hipótese precisa ser medida, não presumida.

## 3. Arquitetura
- Core: decisão determinística, sem privilégios de execução.
- Sensor: normalização de eventos autorizados.
- Profile: políticas explícitas, versionadas e verificáveis.
- Shield: executor independente, com escopo mínimo e reversão.
- Memory: registros limitados, minimizados e auditáveis.
- Integrity: verificação de políticas, binários e atualizações.
- Protocol: cooperação futura autenticada, opcional e sujeita a validação local.

Modalidades: Native (agente local), Gateway (proteção externa do tráfego observável), Embedded (integração autorizada pelo fabricante). Equipamentos fechados e comprometimento de firmware constituem limites explícitos.

## 4. Modelo preliminar de ameaças
Considerar autenticação abusiva, alterações não autorizadas, comunicação proibida, elevação indevida de privilégio, falsificação de eventos e alertas, exaustão de recursos, falhas de atualização e comprometimento do próprio agente. O núcleo não assume que sensores, rede ou pares sejam sempre confiáveis. Um atacante com controle do sistema subjacente pode impedir observação e execução confiáveis; a proteção não é absoluta.

## 5. Contrato inicial de eventos e decisões
Eventos contêm versão de esquema, identificador local, origem, tipo, instante, sujeito minimizado e evidências disponíveis. Entradas inválidas, desconhecidas ou incompletas geram resultado explícito de incerteza; não são tratadas como prova de ataque. A política contém versão, escopo, regras, ações permitidas e limites. A decisão registra regra, justificativa, versão da política e ação proposta. A v0.2 começa exclusivamente em observação; nenhum bloqueio real é autorizado por este documento.

## 6. Segurança operacional
Separar observação, decisão e execução. Limitar filas, memória, frequência e retenção. Não aplicar contenção somente por alertas de terceiros ou anomalias estatísticas. Antes de habilitar execução, testar autorização, expiração, reversão, proteção de serviços essenciais, recuperação e comportamento sob falha. Definir política de disponibilidade por classe de equipamento. Não criar mecanismos de evasão, persistência oculta ou retaliação.

## 7. Validação
Métricas: consumo em repouso e sob carga, latência p50/p95/p99, taxa de falsos positivos e negativos em conjuntos rotulados, perda de eventos, recuperação e impacto em serviços legítimos. Comparar com baseline sem módulo. Testar entradas malformadas, saturação, relógio inconsistente, falha de sensor, políticas inválidas e alertas não autenticados. Publicar ambiente, versões, dados sintéticos e limitações. Metas numéricas serão calibradas em laboratório, não anunciadas como resultados.

## 8. Roadmap
- 0.1.0: manifesto e proposta fundadora.
- 0.2: núcleo e testes de observação Linux.
- 0.3: contenção reversível em laboratório autorizado.
- 0.4+: OpenWrt, outros adaptadores e protocolo cooperativo.
- 1.0: especificação e SDK estáveis somente após validação.

Rust é candidato inicial, não decisão irrevogável. Dependência obrigatória de nuvem: nenhuma. Licença definitiva pendente; publicação da proposta não implica concessão de licença de software.

## 9. Referências
- NIST SP 800-207: https://csrc.nist.gov/pubs/sp/800/207/final
- RFC 8520: https://www.rfc-editor.org/rfc/rfc8520

Referências de arquitetura, não certificações nem prova de novidade.

## 10. Participação
Contribuições, críticas, modelos de ameaças e resultados reproduzíveis podem ser propostos em https://github.com/eusourmr/uim-sid/issues. Não publicar credenciais, dados pessoais nem evidências sensíveis.

**Status histórico (0.1.0):** proposta inicial, anterior aos protótipos. Consulte o roadmap e o histórico para evidências posteriores.

## 11. Revisão estratégica — 17/12/2026

A hipótese passa a abranger uma camada preventiva, adaptativa, cooperativa e frugal. O núcleo determinístico Rust é o destino operacional; Python permanece referência e agente até paridade. Os contratos DEE (evidência), DAL (autorização limitada) e DRR (recuperação verificada) unem as responsabilidades, sem transferir autoridade para fontes externas. Os nomes Sentinel, Genome, Anticipation, Memory, Aegis, Shield, Homeostasis, Recovery, Synapse, Vaccine, Integrity e Mirage designam funções planejadas e não doze processos obrigatórios.

Perfis Native, Server, Web, SDK, Cloud, Gateway, Embedded e Agent serão qualificados separadamente. Primeiro protótipo Web em aplicação própria de laboratório, modo sombra e pontos de autorização explícitos; não substituir a autorização de negócio. Hospedagem compartilhada não pressupõe processo permanente, acesso root/SSH ou cobertura integral. Atualizações de conhecimento são dados, não código arbitrário, e dependem de validação de procedência, expiração, quarentena e proteção contra rollback. A aprendizagem nunca redefine permissões sem validação local.

O roadmap atual substitui a sequência histórica da seção 8. Código licenciado sob Apache 2.0; sem eficácia produtiva demonstrada ou garantia de imunidade. [Roadmap vigente](ROADMAP.md) · [Posicionamento](POSITIONING.md).
