# 0.7.4 — Behavior & Trust
[English](BEHAVIOR.en.md)

Dois motores lógicos independentes no_std, sem heap, unsafe ou dependências Cargo externas: comportamento de eventos normalizados locais e limites de metadados cooperativos. A CLI std oferece replay local e observação de rede. Nenhum motor autoriza DAL, bloqueia o SO ou atribui autoria a IA. Segurança de eventos nativos continua não implementada. Os limiares são heurísticas experimentais, não parâmetros calibrados de produção.

## Comportamento
Instância por contexto de observação único; eventos fornecidos pelo chamador com sequência u64 crescente não nula, instante monotônico em segundos u64 não decrescente, alias u32 não nulo e categoria failure/success/change. Alias é pseudônimo de origem, não identidade verificada. Não misturar recursos/contextos em uma instância. Janela deslizante de 60 s, 64 eventos; expirar quando idade >=60. Não substituir eventos em saturação; registrar perda, manter lacuna de saturação até 60 s após a última perda. Sequências antigas/duplicadas recusadas. Recuo do relógio limpa eventos e trava instância; lacuna explícita de sensor permanece até nova instância. Sinais podem coexistir, não são prova de ataque.
| Bit | Sinal | Condição |
|---|---|---|
| 1 | Persistência | >=5 falhas de um alias |
| 2 | Distribuição | >=12 falhas, >=6 aliases |
| 4 | Cadência intensa | >=8 falhas com idade <5 s |
| 8 | Correlação | >=5 falhas e >=1 mudança na janela |
| 16 | Saturação | evento descartado na janela |
| 32 | Lacuna | falha de relógio ou cobertura declarada |

Nenhum relatório remoto entra no motor comportamental. Identificadores falsos, eventos reordenados, tráfego benigno intenso e deriva da normalidade continuam fontes de erro; o chamador deve validar procedência e separar contextos.

## Confiança cooperativa
Até 8 aliases provisionados localmente (zero desabilitado), 16 relatos ativos globais, até 4 por par. Cada relato: peer u32, id 16 bytes não nulos, issued/expires u64, validade 1–600 s, issued <= now < expires. Deduplicar par/id entre relatos ativos, sem expulsar outros registros para acomodar novos. Revogar remove relatos e impede admissão nessa instância. Recuo de relógio limpa e trava. Resultado máximo review_only. Quota limita ocupação, não taxa de rede/CPU; identidade é metadado fornecido pelo chamador, não autenticação. Sem persistência, sem defesa Sybil, sem integração automática com Store Ed25519 v2, sem proteção entre sessões ou contra replay após expiração. Relatos não equivalem a fontes independentes. Próximos gates: autenticação antes da admissão, quotas persistentes de taxa e recursos, limites de broker e testes de participantes comprometidos.

## Linha de base de rede real
Oito amostras válidas de total TCP do namespace Linux constituem referência de média móvel inteira; a partir da nona, aumento de pelo menos 8 conexões e pelo menos 2x a média resulta review e não treina a referência. Outros valores atualizam a janela. Falta de métrica limpa a linha de base. Não é detector de ataques, nem vê conexões Windows nesta versão. Mede conexões estabelecidas, não tentativas; não inferir autoria. No Windows e plataformas sem métrica, missing é esperado.

## CLI e testes
--behavior-conformance: 17 cenários (9 comportamento, 8 quotas); --behavior-replay: stdin TSV ASCII, até 64 KiB e 1024 registros, sem caminho fornecido a comando, formato sequence TAB at TAB alias TAB kind, um contexto, ordem crescente, EOF termina. Retorna agregados finais e OR dos sinais observados; provenance_verified=false. Sem registrar aliases ou dados brutos. Use apenas eventos normalizados autorizados ou sintéticos.
--baseline N: 1–120 amostras, intervalo de aproximadamente 1 s, JSONL, sem persistência. Doctor inclui 18 vetores governança +22 ODP +17 comportamento/confiança. Menu 6 laboratório, 7 linha de base 12 amostras.
65 testes Rust previstos (38 anteriores +13 comportamento +10 limites +4 CLI); 205 Python preservados. Homologação pendente. A versão anterior 0.7.3 passou 38 testes em Ubuntu WSL 2 x86_64, 40 vetores, RSS Doctor 2379776 bytes e pico de observação 2514944 bytes em 10 amostras; não comparar funcionalidade parcial ao agente Python completo.

```bash
cd ~/UIM-SID
git pull --ff-only origin main
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo build --release --locked --offline --manifest-path rust/Cargo.toml
./rust/target/release/uim-native --doctor
./rust/target/release/uim-native --behavior-conformance
./rust/target/release/uim-native --baseline 30
printf '1\t1\t1\tfailure\n2\t2\t1\tfailure\n3\t3\t1\tfailure\n4\t4\t1\tfailure\n5\t5\t1\tfailure\n' | ./rust/target/release/uim-native --behavior-replay
```
Próxima etapa: OpenWrt experimental, preservando gates de autenticação e avaliação adversarial. [Posicionamento](POSITIONING.md).

## Atualização 0.7.5
0.7.4 aprovada em 65 testes e 57 vetores em cada ambiente Windows e WSL 2. [Perfil de borda](EDGE.md) acrescenta quotas de admissão por janela fixa em memória e benchmark sintético limitado; não é limitação autenticada de taxa ou validação física de roteador. Linha de base Windows recebe TCP quando disponível. Superioridade de mercado não comprovada.
