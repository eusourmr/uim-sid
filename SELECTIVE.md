# UIM/SID 0.7.0 — Selective Defense
[English](SELECTIVE.en.md)

Primeira intervenção na camada de aplicação, limitada a serviço de laboratório do próprio UIM. TCP real em 127.0.0.1 com porta efêmera; duas operações fixas de um byte: carga de teste e canal essencial sintético. O sistema recusa a operação de teste durante uma concessão temporária, mantendo a operação essencial. Não recusa a conexão TCP, não modifica firewall, rotas, processos, arquivos ou serviços externos. Nenhum servidor persistente, elevação, comando remoto ou integração automática a decisões de sensores.

## Ciclo de segurança
Proposta local para o único alvo permitido (lab.workload), prazo inteiro 1–30 s, confirmação explícita com token descartável válido por 10 s, uma concessão de cada vez, sem renovação durante atividade. Expiração verificada antes de cada decisão; reversão manual; saída do contexto libera o estado. Falha de relógio libera a restrição e impede novas concessões naquela instância. O canal essencial nunca é alvo. Auditoria em memória limitada a 64 eventos, sem tokens, IPs ou dados de usuário. Não é registro forense. A demonstração usa relógio controlado para acelerar a expiração, sem alegar teste de duração real. Aprovação é local à instância de laboratório, não autenticação de operador de produção.

## Executar (PowerShell comum)
```powershell
cd "$HOME\Desktop\UIM-SID"
py -3 -B core/selective.py --demo
py -3 -B core/doctor.py --self-test --require-trust
```
Resultado esperado: allow → deny (carga de teste); essential allow; after_rollback allow; after_expiry allow; active_after false; os_enforcement false. 197 testes previstos (177 anteriores + 20). Nenhuma alteração do sistema.

## Limites e próximos gates
0.6.7: 177 testes aprovados no Windows local (16/12/2026), assinatura oficial ainda ausente. 0.7.0: inventário de 79 arquivos; novo manifesto de inventário não é compatível automaticamente com inventários antigos. Verificação em laboratório não comprova procedência da distribuição. Antes de implementar adaptadores de intervenção do SO, exigir instalação protegida, procedência independente, política de serviços essenciais, autorização específica, reversão independente, teste de falha e ambiente isolado. Nenhuma defesa de produção nesta versão.
