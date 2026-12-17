# Open Defensive Protocol (ODP) — rascunho 1
[English](PROTOCOL.en.md)

Perfil lógico de laboratório, independente de linguagem. Não é padrão reconhecido, formato de rede, credencial de produção ou protocolo criptográfico completo. Implementação Rust no_std sem dependências externas, sem unsafe ou alocação no núcleo. Não serializar diretamente structs Rust. Nenhum efeito no SO. O envelope cooperativo Ed25519 v2 existente permanece inalterado. Futuro importador deverá verificar assinatura e destinatário antes de classificar relato remoto; autenticidade não equivale a veracidade.

## Tipos normativos
Id: 16 bytes não nulos. Digest: 32 bytes não nulos, referência opaca a valor calculado/verificado externamente. Inteiros sem sinal, tempo u64 em segundos monotônicos de uma única sessão controlada pelo chamador, duração u16. Enums fechados. Igualdade exata. Campos obrigatórios. Identidade, evidência, política, plano e confirmação são dados sintéticos; não há autenticação de operador, assinatura DAL/DRR, verificação DEE nativa, relógio protegido, serialização de rede ou persistência. Futuro perfil de transporte deverá definir codificação canônica, domínios criptográficos, nonce imprevisível e replay persistente.

## DEE — Digital Evidence Envelope
Campos: id, issuer, recipient, resource (Id), digest (Digest), source (LocalLab ou LegacyPeer), issued, expires (u64). Validar destinatário, não nulos, issued <= now < expires, validade 1–600 s. LocalLab exige issuer=recipient; LegacyPeer exige issuer diferente. Metadados locais não provam origem; LegacyPeer apenas revisão, não origina DAL. Não transportar comando, IP, payload livre ou segredo neste perfil. Qualidade, independência e contexto reais dependem de gates externos.

## DAL — Defensive Action Lease
Campos: session, authority, resource, evidence_id (Id); sequence (u64); evidence_digest, policy, plan (Digest); duration (u16); proposed_at, approval_expires (u64). Única operação implícita: restrição lógica lab.workload. Propor somente com DEE local válida do mesmo recurso, dez critérios de governança satisfeitos, orçamento e estado disponível. Aprovar somente com correspondência exata da proposta, confirmação explícita, nova avaliação dos critérios e mesma duração, antes de min(proposta+10, expiração DEE). A concessão dura 1–30 s e não pode ultrapassar validade da DEE. Uma pendente/ativa, duas ativações por sessão, sequência crescente por proposta. Sem renovação automática. Restrição avaliada com tick em cada consulta; nenhum watchdog independente. Expiração/revogação/reversão libera estado e exige recibo. Recuo de relógio libera e trava novas concessões. Não comprova proteção contra replay entre processos: reinício perde estado.

## DRR — Defensive Recovery Receipt
Campos: session, sequence, resource, plan, reason (Manual, Expired, Revoked, ClockFault), rollback_reported (bool), probe (Restored, NotRestored, Unknown), result (Restored, Failed, Unknown). Somente no estado RecoveryRequired, uma vez e com a DAL original idêntica. Restored somente com rollback_reported=true e probe=Restored. Failed se probe=NotRestored; demais Unknown. Sonda é relato sintético do chamador, não observação independente autenticada. Falha ou desconhecido impede novas concessões na sessão. Nunca confundir comando de reversão com recuperação real.

## Máquina de estados
Idle → Pending → Active → RecoveryRequired → Closed. Pending cancelada/expirada → Idle. Closed(Restored) permite nova proposta dentro de orçamento, se relógio válido; Closed(Failed/Unknown) não permite. Ativo essencial nunca é restringido. Erros de aprovação não consomem orçamento; expirados/rejeitados não ativam.

## Conformidade
Fixture: session=16 bytes 01, authority=02, resource=03, policy=32 bytes 04, plan=05, evidence_id=06, digest=07 (cada valor repetido no respectivo tamanho). DEE local issuer=recipient=authority; issued=100, expires=130; todos os critérios de governança verdadeiros, critical=false; duração=5. "Propor" em 100; "aprovar" em 101, true; "ativar" equivale aos dois passos. Alterações no quadro prevalecem. Valores hexadecimais abreviados representam bytes repetidos. Saída TSV ASCII: nome, tab, resultado; uma linha por caso, sem campos extras. 
| Caso | Operações | Resultado |
|---|---|---|
| local | DEE local válida, instante 100 | local_lab |
| peer | DEE LegacyPeer, emissor 08, propor | peer_review_only |
| wrong_recipient | Destinatário 08, validar para 02 | invalid |
| stale | Validar DEE em 130 | stale |
| critical | Propor com ativo crítico | ineligible |
| essential | Propor alvo essencial | ineligible |
| resource | DEE recurso 09, propor | mismatch |
| tamper | Propor, alterar policy para 09, aprovar | mismatch |
| unconfirmed | Propor, aprovar com confirmed=false | mismatch |
| approval_expired | Propor em 100, aprovar em 110 | wrong_state |
| replay | Ativar, repetir aprovação em 102 | wrong_state |
| coverage_lost | Propor, aprovar sem cobertura | ineligible |
| preserve | Ativar, consultar carga e canal essencial em 102 | preserved |
| expiry | Ativar, consultar carga em 106, recibo restaurado com motivo Expired | released |
| clock | Ativar, consultar carga em 99, tick 200 continua falho | released |
| manual | Ativar, rollback 102, recibo true/Restored | restored |
| unknown | Ativar, rollback 102, recibo true/Unknown | unknown |
| failed | Ativar, revogar 102, recibo true/NotRestored | failed |
| premature | Ativar, recibo antes da liberação | wrong_state |
| wrong_receipt | Ativar, rollback 102, incrementar sequência da DAL do recibo | mismatch |
| unknown_blocks | Ativar, rollback 102, recibo desconhecido, propor em 103 | busy |
| budget | Ativar, rollback 102, recibo restaurado; propor 103, aprovar 104, rollback 105 e recibo restaurado; propor 106 | budget |

```powershell
cd "$HOME\Desktop\UIM-SID"
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo run --locked --offline --manifest-path rust/Cargo.toml -- --protocol-conformance
```

22 vetores ODP em [protocol.tsv](conformance/protocol.tsv), além de 18 vetores de governança. 24 testes Rust previstos no total (9 anteriores + 14 novos do núcleo + 1 dos vetores), 205 Python preservados. Homologação pendente. Veja [modelo de ameaças](THREAT-MODEL.md).

## Codificação canônica sem assinatura 0.7.6
Serialização DEE/DAL/DRR explícita com tamanho fixo; sem decoder, assinatura ou transporte. [Layout dos campos](INTEROP.md#codificação-odp). Homologação laboratorial anterior não autentica os bytes.
