# UIM/SID 0.6.6 — Cooperative Continuity
[English](CONTINUITY.en.md)

Fila SQLite opcional separada do histórico e confiança. Até 64 envelopes v2 assinados, 8 por lote, 5 tentativas, validade original máxima 600 s. Reserva transacional antes de enviar, espera mínima de 40 s e crescente até 240 s. Sem renovação ou retransmissão automática. Recibo do transporte TLS remove accepted/duplicate; capacidade recusada permanece. Esgotados permanecem até expirar. Limpeza ao operar, sem apagamento seguro. Proteja arquivos por ACL. Sem chaves privadas no banco, daemon, comando remoto ou intervenção.

## Uso experimental
Após provisionar identidade e confiança conforme TRUST.md e TRANSPORT.md, substitua os marcadores:
```powershell
py -3 -B core/outbox.py add --queue FILA --local-public PUBLICO --trust-db CONFIANCA --peer-cert CERT_PAR --input RELATO
py -3 -B core/outbox.py status --queue FILA --local-public PUBLICO
py -3 -B core/outbox.py flush --queue FILA --local-public PUBLICO --trust-db CONFIANCA --peer-cert CERT_PAR --private PRIVADO --cert CERT_LOCAL --host IPV4_PRIVADO --allow-lan
```
Receptor autorizado deve estar disponível. Sem encaminhamento de portas ou alteração de firewall. Falha parcial pode ter registrado relatos; repetir envelope não duplica relatos ativos. Revogação registrada impede novo flush. Fila não é registro forense; recibo não comprova veracidade. Painel mostra tempo estimado desde criação do processo.

Homologação: 163 testes previstos, incluindo reserva e persistência simuladas; TLS real em loopback testado separadamente. Entrega pela fila entre equipamentos e assinatura de releases pendentes.
