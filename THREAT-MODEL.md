# Modelo de ameaças cooperativo UIM/SID — rascunho 1
[English](THREAT-MODEL.en.md)

Ativos: autoridade local, disponibilidade, privacidade, integridade, auditoria e recuperação. Fronteiras: sensores, política, pares, autorização, adaptador e recuperação independente. Adversário pode comprometer pares, forjar metadados, saturar endpoints, adulterar arquivos locais desprotegidos e interferir em relógios. Comprometimento total do SO está fora das garantias. Revisão pública de desenho, não auditoria independente.

| Ameaça | Limite atual | Gate obrigatório |
|---|---|---|
| Relato falso/par comprometido | Remoto só revisão; assinatura não prova verdade. | Validação local, independência, quotas por par. |
| Adulteração/replay | Igualdade integral, sequência e estado em memória. | Assinatura, nonce, revogação persistente. |
| Autoridade forjada | Confirmação sintética, não controle de acesso. | Autenticação, instalação protegida, separação de privilégios. |
| Relógio/processo/energia | Recuo libera estado em memória; sem efeito no SO. | Watchdog independente e recuperação após reinício. |
| Recibo falso | Resultado desconhecido/falho bloqueia próxima concessão. | Sonda independente autenticada, auditoria durável. |
| Saturação/DoS | Estado fixo, 1 pendente/ativa, 2 ativações; sem listener ODP. | Limites de broker, parser, filas, CPU, teste de carga. |
| Distribuição adulterada | Inventário local e laboratório; extras não verificados. | Distribuição assinada, inventário fechado, verificador independente. |
| Indisponibilidade crítica | Alvos essenciais/externos recusados. | Mapear dependências reais, reversão e piloto isolado. |

Sem intervenção de produção, listener ODP público, retaliação ou comandos externos. Autenticidade, qualidade de evidência, autoridade e recuperação são propriedades independentes. Avanço condicionado a resultados medidos e revisão independente.
