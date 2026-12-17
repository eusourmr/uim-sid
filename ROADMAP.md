# Roadmap estratégico UIM/SID
[English](ROADMAP.en.md)

## Direção institucional
UIM/SID é uma arquitetura aberta de imunidade digital distribuída, destinada a governar, limitar, verificar e reverter intervenções defensivas, integrando evidências locais e cooperativas sem transferir a terceiros a autoridade sobre o equipamento protegido. UIM designa a camada de especificação e governança; SID, a implementação de referência e seus adaptadores. São dimensões do mesmo projeto, não produtos independentes. Rust é o núcleo operacional pretendido; Python permanece como laboratório, referência e agente atual até qualificação de substituição.

## Evidência de partida
0.7.1, commit 3632458: em 16/12/2026, log Windows local registrou 205/205 testes Python, 8/8 Rust, 18/18 cenários equivalentes e build release em 1,27 s. Isso comprova apenas os cenários e plataforma testados. A revisão do console é posterior e requer novos testes. Não existe assinatura oficial, defesa de SO homologada, firmware funcional ou auditoria independente.

## Contratos propostos
- **DAL — Defensive Action Lease:** autorização local vinculada a identidade, recurso, operação, política, evidência, prazo, orçamento, nonce e plano de recuperação. Elegibilidade não equivale a autorização. Revogação, expiração, proteção de ativos críticos e controle de repetição são obrigatórios.
- **DEE — Digital Evidence Envelope:** procedência, autoria, contexto, qualidade, validade, privacidade, escopo e autenticidade; relatos remotos não constituem verdade ou autoridade. Compatibilidade com o envelope v2 existente deve ser definida explicitamente.
- **DRR — Defensive Recovery Receipt:** evidência da tentativa de reversão e verificação separada do retorno operacional, incluindo resultado desconhecido ou falho. Não declarar recuperação apenas por emissão de comando.

Nomes propostos, não padrões reconhecidos. Especificações independentes da linguagem, interoperáveis, com versionamento, campos canônicos, limites, máquinas de estado, vetores positivos/negativos e critérios de conformidade. Comparar com práticas e padrões existentes sem reivindicar ineditismo.

## Fases e critérios de avanço
| Versão | Marco | Entrega / gate |
|---|---|---|
| 0.7.2 | Open Defensive Protocol | DAL, DEE e DRR: contratos versionados, especificação independente de linguagem, ciclo de concessão e recuperação em Rust, vetores de conformidade, modelo de ameaças público. |
| 0.7.3 | Native Portability | Linux x64 e ARM64 primeiro; sensores somente leitura, limites e equivalência. Preservar Windows. |
| 0.7.4 | Behavior & Trust | Detecção comportamental distribuída, cadência, persistência, mudanças após recusa, limites por participante, saturação e envenenamento. |
| 0.7.5 | Edge Immunity | OpenWrt experimental ARM64; avaliar MIPS e RISC-V, memória e compatibilidade de firmware; nenhum suporte presumido. |
| 0.7.6 | Interoperability | Adaptadores Wazuh e CrowdSec; mapeamentos Sigma, OCSF, STIX/TAXII e CACAO. Console e interface nativa separada. |
| 0.7.7 | Cooperative Pilot | Regressão local aprovada; piloto físico pendente. |
| 0.7.8 | Adversarial Qualification | Falhas, saturação, origem falsa, replay, integridade fechada, recuperação e navegação. |
| 0.7.9 | Immunity Profile | Genome: identidade declarada, observada e validada; inventário e ativos essenciais. |
| 0.8.0 | Native Aegis | Decisão Rust, autoridade local autenticada e contratos defensivos. |
| 0.8.1 | Anticipation | Exposição e vulnerabilidades aplicáveis ao inventário local; recomendações verificáveis. |
| 0.8.2 | Web Immunity | Adaptador PHP/API em laboratório próprio, modo sombra e autorização antes de operação sensível. |
| 0.8.3 | Universal SDK | Pontos de decisão/execução e vetores de conformidade entre linguagens. |
| 0.8.4 | Vaccine & Memory | Conhecimento assinado, validade, quarentena, aprendizagem validada e reversão. |
| 0.8.5 | Independent Review | Revisão externa, distribuição assinada e evidências públicas. |
| 0.8.6 | Homeostasis | Limites de intervenção e verificação independente da continuidade e recuperação. |
| 0.8.7 | Synapse Federation | Cooperação opt-in, revogação e resistência a envenenamento entre domínios. |
| 0.8.8 | Server & Cloud | Linux físico, servidores, containers e microsserviços. |
| 0.8.9 | Accessible Immunity | Instalação verificável, interface essencial/profissional e testes humanos. |
| 0.9.0 | Governed Autonomy | Autonomia local restrita, reversível e mensurável, por perfil qualificado. |
| 0.9.5 | Embedded Profiles | Gateway e Embedded com validação física por arquitetura. |
| 1.0.0 | Universal Immunity | Especificação e SDK estáveis; somente perfis qualificados. |

## Frentes transversais

**Detecção:** ir além de 5 falhas/IP/60 s; contadores limitados por janela, distribuição, cadência, persistência, correlação, desvios de normalidade e saturação. Tráfego sintético distribuído e benigno; medir falso positivo/negativo, latência e memória. Não atribuir autoria a IA apenas pelo comportamento. Não depender de LLM.

**Cooperação:** autenticidade não é veracidade; distinguir quantidade de relatos de independência, tratar origens falsas e participantes comprometidos, limites de contribuição por par e globais, validação local, revogação e suspensão, replay, expiração, DoS no broker, pressão de fila e degradação segura. Nenhum consenso externo concede autoridade de intervenção local. Piloto pequeno e autorizado antes de expansão.

**Borda:** Linux x64 e ARM64 antes de expandir Windows; manter Windows atual, OpenWrt ARM64 experimental, MIPS sob avaliação, macOS posterior, RISC-V e microcontroladores sob pesquisa. `no_std` não prova funcionamento em firmware. Metas propostas, não medidas: agente nativo 8 MiB, núcleo mínimo 2 MiB, perfil embarcado 256 KiB; comparar perfis equivalentes e medir recursos reais, inclusive picos.

**Mirage:** pesquisa futura de iscas e serviços simulados apenas em recursos próprios e laboratórios isolados. Sem retaliação, propagação ou interação ofensiva com terceiros; revisão ética e técnica antes de piloto. Não depende de enganar modelos para a proteção principal.

**Interoperabilidade:** integrar em vez de substituir Wazuh/CrowdSec; Sigma para regras, OCSF para eventos, STIX/TAXII para inteligência e CACAO para orquestração. Mapeamentos não equivalem a conformidade certificada. Evidências importadas passam pelos mesmos gates locais.

**Superfície de ataque e distribuição:** inventário fechado em raiz protegida, dependências e toolchain verificáveis, chaves separadas, verificador independente, auditoria externa e modelo de ameaças atualizado. Negar entradas inesperadas; testar arquivos adicionais, links, concorrência, corrupção e falhas. A versão atual não verifica extras nem prova ambiente de execução confiável.

**Interface:** console Rust independente; GUI nativa separada, opcional, bilíngue, sem elevar por padrão. Identidade visual oficial azul-noite/ciano. Python não é removido até paridade funcional, testes em plataformas-alvo e orçamento comprovado.

## Gates universais
Evidência contextualizada, autoridade local, escopo, preservação de serviços essenciais, proporcionalidade, duração/reversibilidade, auditoria e recuperação verificada. Frugalidade, local-first, privacidade, cooperação descentralizada, sem retaliação, código aberto e paridade PT-BR/EN. Avanço condicionado a resultados; versões não são datas ou garantias.

## Estado da entrega 0.7.2
Perfil de laboratório e modelo Rust limitado publicados: [ODP](PROTOCOL.md), [modelo de ameaças](THREAT-MODEL.md). Homologação e perfil de transporte autenticado pendentes; sem ação no SO.

## Estado da entrega 0.7.3
0.7.2 homologada localmente Windows: 205 Python, 24 Rust, 40 vetores, console operacional. Métricas nativas somente leitura publicadas; WSL 2 primeiro ambiente de homologação Linux, qualificação física e multiplataforma pendentes. [Portabilidade](PORTABILITY.md).

## Estado da entrega 0.7.4
0.7.3 Linux WSL 2 x64 aprovada em 38 testes; sensor Windows ainda pendente. Comportamento e limites cooperativos de ocupação publicados em Rust; linha de base real Linux; adaptadores de eventos, admissão autenticada e limites de taxa pendentes. [Comportamento](BEHAVIOR.md), [gates de comprovação competitiva](POSITIONING.md). Manter os gates de segurança nas etapas OpenWrt e piloto; versão não equivale à homologação.

## 0.7.5 — Edge Immunity
0.7.4 homologada localmente Windows e Linux WSL 2 (65 testes e 57 vetores em cada). 0.7.5 acrescenta perfil de borda somente leitura, TCP Windows, limites de taxa cooperativos e carga sintética; 78 testes previstos Linux/macOS, 82 Windows, 60 vetores. [Guia de borda](EDGE.md). Build atual e homologação física OpenWrt pendentes. Admissão autenticada, eventos de segurança nativos e recuperação independente continuam gates.

## 0.7.6 — Interoperability
0.7.5 homologada localmente (82 Windows, 78 WSL 2; 60 vetores cada). Agregação limitada de evidências, ponte Python→Rust, importação restrita Wazuh/CrowdSec e serialização ODP sem assinatura. 98/94 testes Rust e 219 Python aprovados localmente; 60 vetores preservados. [Guia](INTEROP.md). Coleta de segurança integralmente Rust, recuperação independente, GUI nativa, mapeamentos padronizados, transporte autenticado e validação física de borda continuam gates. Superioridade de mercado não comprovada.

## Diretriz de universalização
**Diretriz aprovada em 17/12/2026:** universalidade por contratos, prevenção por pontos de controle e adaptação sob governança. O UIM/SID é uma camada complementar incorporável, não outro antivírus, WAF ou EDR. A finalidade governa a implementação: substituir componentes quando necessário, preservando evidências, contratos, identidade visual e histórico. Não reivindicar superioridade ou ineditismo sem comprovação.

A prevenção começa antes da exploração pela identificação de exposição, e antes do efeito de uma operação pela mediação em ponto de controle autorizado. Anomalia, risco estimado e relato remoto não concedem autoridade. DEE/DAL/DRR vinculam evidência, autorização, intervenção limitada e recuperação independente. Aprender em sombra, separar identidade declarada/observada/validada, impedir promoção automática de comportamento não verificado. Atualizações de conhecimento são dados e políticas assinados, versionados, limitados, expiráveis, com quarentena, prevenção de rollback e congelamento; não executam código arbitrário. Operação local continua sem rede, com cobertura degradada explícita. Não substituir autenticação, backups, correções ou controles existentes.

Rust permanece destino do núcleo; Python permanece referência até paridade. Sem dependência obrigatória de nuvem ou LLM. Logomarca oficial assets/logo.webp, sem redesenho. Nomes funcionais propostos não implicam implementação.

### Doze responsabilidades funcionais
| Função | Responsabilidade |
|---|---|
| Sentinel | Observação e cobertura explícita. |
| Genome | Identidade, inventário, dependências e comportamento legítimo. |
| Anticipation | Exposição e avaliação preventiva. |
| Memory | Conhecimento limitado, validado e reversível. |
| Aegis | Decisão contextual e autoridade local. |
| Shield | Execução autorizada, limitada e reversível. |
| Homeostasis | Continuidade e prevenção de respostas excessivas. |
| Recovery | Restauração verificada independentemente. |
| Synapse | Cooperação sem autoridade remota. |
| Vaccine | Atualizações autenticadas de conhecimento. |
| Integrity | Procedência, integridade e privilégio mínimo. |
| Mirage | Pesquisa defensiva em laboratório próprio isolado. |

### Perfis planejados
| Perfil | Escopo |
|---|---|
| Native | Computadores pessoais; adaptadores Windows/Linux/macOS. |
| Server | Serviços, autenticação, integridade e dependências. |
| Web | Sites, APIs e middleware; PHP sem root ou SSH quando aplicável. |
| SDK | Operações sensíveis integradas pelo desenvolvedor. |
| Cloud | Containers, workloads e microsserviços. |
| Gateway | Controles e tráfego observáveis da rede. |
| Embedded | Integração autorizada pelo fabricante e limitada por recursos. |
| Agent | Governança de ferramentas e operações de agentes de IA. |

Cada perfil requer autorização, adaptação, cobertura e qualificação próprias. Gateway não implica visibilidade de conteúdo criptografado; Web em hospedagem compartilhada não monitora todo o servidor; Embedded não implica firmware universal.

### Gates de comprovação
Medir prevenção antes do efeito, falsos positivos/negativos com denominadores, latência p50/p95/p99, CPU, RSS/pico, perdas, disponibilidade e recuperação observada independentemente. Medir contaminação da aprendizagem, expiração e rollback de atualizações. Testes humanos de instalação, diagnóstico, alertas, cooperação e revogação; registrar tempo, conclusão, erros e ajuda. Comparar soluções com mesma carga, hardware, configuração e cobertura. Avanço por evidência, não por número de versão. 0.7.8 prioriza falhas adversariais, menu persistente e adaptado à plataforma, marca oficial e gate físico pendente da 0.7.7.

### Evidência local 0.7.7
0.7.7, commit 4eec8df7266d0cdc9e723fed05b7d895e8e5623b7e823fe6aaa4116514485c5c: logs locais de 17/12/2026 registram 228/228 Python Windows sem skips, 98/98 Rust Windows e 94/94 Rust WSL 2 (420 execuções, não 420 testes distintos). TLS mútuo real em loopback com relato sintético aceito; menu inicial aberto nos dois ambientes, entrada Linux inválida rejeitada. Build Windows release 2,11 s. Piloto físico independente, teste visual da GUI, avaliação humana de usabilidade, assinatura oficial e eficácia de produção pendentes.
