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
| 0.7.7 | Cooperative Pilot | Piloto autorizado entre equipamentos físicos de pequena comunidade, privacidade, revogação e continuidade. |
| 0.7.8 | Adversarial Qualification | Testes diferenciais, falhas de relógio e processo, recuperação independente, inventário extra, origens falsas, DoS, replay, limites e benchmarks. |
| 0.8.0 | Native Aegis | Núcleo Aegis em Rust; escalonamento proporcional, políticas locais, continuidade de serviços críticos. |
| 0.8.5 | Independent Review | Revisão externa, correções, procedência assinada e distribuição protegida; publicar limitações. |
| 0.9.0 | Governed Autonomy | Autonomia restrita por concessões verificáveis, orçamento e recuperação independente; intervenção de SO somente em ambiente autorizado após gates. |
| 0.9.5 | Embedded Profiles | Perfis Gateway e Embedded específicos de arquitetura; teste físico, limites e integração com fabricante. |
| 1.0.0 | Universal Immunity | Especificação aberta estável e implementação Rust qualificada para perfis comprovados; não promessa de invulnerabilidade. |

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
0.7.5 homologada localmente (82 Windows, 78 WSL 2; 60 vetores cada). Agregação limitada de evidências, ponte Python→Rust, importação restrita Wazuh/CrowdSec e serialização ODP sem assinatura. 98/94 testes Rust e 219 Python previstos; 60 vetores preservados. [Guia](INTEROP.md). Coleta de segurança integralmente Rust, recuperação independente, GUI nativa, mapeamentos padronizados, transporte autenticado e validação física de borda continuam gates. Superioridade de mercado não comprovada.

## 0.7.7 — Cooperative Pilot (candidata)
0.7.6 homologada localmente: 98 Rust Windows, 94 WSL 2, 219 Python, 60 vetores. Entrada guiada e piloto Python limitado com transporte existente. 228 testes Python previstos; Rust 98/94 preservados como meta de regressão. Piloto físico, regressão e testes humanos de usabilidade pendentes. [Guia](PILOT.md).
