# UIM Aegis — Protocolo de emergência (proposta)

[English](EMERGENCY.en.md)

Objetivo: limitar dano sem transformar a defesa em indisponibilidade. Nenhuma política de bloqueio global automático. Aplicação futura somente em ativos próprios/autorizados, conforme política local.

Estados: normal → investigar (sinal isolado, sensor cego ou evidência incerta) → recomendar isolamento seletivo (evidências corroboradas e independentes, ativo delimitado) → revisão crítica (ativo essencial, visibilidade incompleta ou impacto amplo) → recuperação validada. A interrupção de segmento exige autoridade explícita e plano de continuidade; desligamento é último recurso. Nunca interromper indiscriminadamente sistemas médicos, industriais, emergência, backups íntegros, canais de gestão e recuperação. Política por ativo, dependências, autorização, expiração/revisão, reversão testada e canal de gestão independente. Expiração não deve reabrir um ativo comprovadamente comprometido sem revisão; falhas de rollback exigem escalonamento humano.

Preservar evidências com acesso restrito, horário, origem, integridade e retenção limitada; não apagar logs ou arquivos. Alertar responsáveis autorizados por canal independente, sem difundir dados brutos, segredos ou indicadores não verificados. Cooperação futura: mensagens assinadas, validade limitada, revogação, reputação de origem e verificação local; sinal externo nunca ordena bloqueio em outro dispositivo. Evitar ataques de negação de serviço induzidos por falsos alertas e tempestades de notificações. Reabertura gradual após erradicação, verificação e aprovação. O modelo emergency.py é sintético: categorias distintas não comprovam independência real. Não controla firewall, não envia alertas reais e não toma decisões de produção.

Referências: NIST SP 800-61r3 (https://csrc.nist.gov/pubs/sp/800/61/r3/final); CISA StopRansomware (https://www.cisa.gov/stopransomware/ransomware-guide).
