# UIM/SID 0.6.3 — Secure Cooperation
[English](TRANSPORT.en.md)

Transporte experimental TLS 1.3 mútuo, com certificado Ed25519 do próprio dispositivo, confiança explícita do módulo TRUST, certificado exato fixado e confirmação de lote. Sem DNS, CA pública, descoberta automática, nuvem, portas públicas, daemon, encaminhamento, comando remoto ou contenção. A assinatura do envelope v2 continua obrigatória; remetente deve coincidir com a identidade TLS. Certificado autoassinado válido por 30 dias, renovação manual em arquivo novo e redistribuição autenticada. A chave de identidade é reutilizada para TLS nesta etapa experimental; separação de chaves e rotação automatizada ficam pendentes.

## Homologação sem administrador
Na pasta do projeto, com dependência criptográfica já instalada:
```powershell
py -3 -B core/doctor.py --self-test --require-trust
```
118 testes esperados (104 anteriores + 14 novos), incluindo troca real TLS em loopback com evidência sintética. Não altera firewall, não cria identidade permanente. O diagnóstico mede memória antes de importar trust, após criptografia e após laboratório TLS; não são picos contínuos. O núcleo e o sensor sem opção assinada não importam trust. O diagnóstico sem --require-trust ainda executa testes de transporte se a dependência estiver presente.

## Dois equipamentos autorizados (laboratório)
Antes, configure uma identidade e cadastre a chave pública do outro dispositivo em cada banco separado, conforme TRUST.md. Confira impressões digitais por canal independente. Gere certificado usando chave privada criptografada existente:
```powershell
py -3 -B core/transport.py cert-create --private CHAVE_PRIVADA --out CERTIFICADO_NOVO
```
Compartilhe somente certificado e identidade pública; confira o certificado com o operador autorizado e distribua por canal confiável. Nunca compartilhe chave privada. Em B, use o IPv4 privado real da interface autorizada; em A, o mesmo endereço de B. Substitua todos os marcadores:
```powershell
py -3 -B core/transport.py receive --host IPV4_PRIVADO_B --allow-lan --private CHAVE_B --cert CERT_B --peer-cert CERT_A --db BANCO_B
py -3 -B core/transport.py send --host IPV4_PRIVADO_B --allow-lan --private CHAVE_A --cert CERT_A --peer-cert CERT_B --db BANCO_A --input RELATO_ASSINADO_PARA_B
```
Os comandos rodam em equipamentos distintos. O relato é exportado previamente pelo trust.py. Por padrão, apenas 127.0.0.1; somente IPv4 loopback/RFC1918 explícito; não exponha à Internet, não abra portas no roteador, não desabilite firewall. Se a política da rede não permitir, permaneça em loopback. Um receptor aguarda uma conexão por até 30 s; handshake e troca têm limites de tempo separados de 8 s. Até oito envelopes de 4 KiB, um lote por sessão, sem fila persistente ou reconexão automática. Em falha parcial, alguns relatos podem ter sido registrados; retransmissão manual do mesmo envelope antes de expirar é idempotente. Recibo confirma aceitação, duplicidade ou capacidade, não veracidade nem intervenção.

## Aegis
Receptor Broker pode consultar banco assinado existente: `--signed-db BANCO_PRIVADO --identity-public IDENTIDADE_PUBLICA_LOCAL`. Não combine com HMAC legado. Estado distingue modelo de confiança; relatos assinados ainda não são evidência independentemente verificada. Nenhum comando de intervenção, notificação externa ou identidade do processo pelo SO. Banco protegido por ACL; sem prova de integridade contra conta comprometida. Homologação em dois equipamentos, resistência a DoS, assinatura de releases, fila persistente e serviço seguro permanecem pendentes.
