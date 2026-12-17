# 0.7.7 — Cooperative Pilot (candidata)
[English](PILOT.en.md)

Windows: após obter o código revisado e instalar Python, abra `windows/welcome.cmd` sem administrador. Escolha painel, diagnóstico, demonstração ou opções profissionais. Linux: `python3 -B core/welcome.py` (painel Windows indisponível). Nenhuma opção instala serviço ou garante proteção integral. Demo requer a dependência opcional de requirements-trust.txt; usa loopback e identidades temporárias.

## Piloto autorizado
Revise código e dependências, use rede privada autorizada, relógios sincronizados e pasta privada fora do Git. No Windows confira ACL da pasta pai. Sem administrador. Substitua marcadores. Em Linux use python3 em vez de py -3.

Em cada dispositivo: `py -3 -B core/pilot.py init --directory PASTA_NOVA_PRIVADA`. Guarde a senha longa e única. Não sobrescreva identidade parcialmente criada. Compartilhe apenas identity.public.json e identity.cert.pem. Confirme por canal independente a impressão digital completa e o certificado.

Nos dois: `py -3 -B core/pilot.py enroll --directory PASTA --peer-public PUBLICO_PAR --peer-cert CERT_PAR --expected IMPRESSAO_CONFIRMADA`.
Em A: `py -3 -B core/pilot.py queue --directory PASTA --peer-cert CERT_B --kind coverage.gap` (relato manual de teste, não detecção).
Em B: `py -3 -B core/pilot.py receive --directory PASTA --peer-cert CERT_A --host IP_PRIVADO_B --allow-lan`.
Em A: `py -3 -B core/pilot.py flush --directory PASTA --peer-cert CERT_B --host IP_PRIVADO_B --allow-lan`.
Não abra portas no roteador nem desative firewall. Se política impedir, use demo local. Use `status --directory PASTA` e `revoke --directory PASTA --peer IMPRESSAO` com core/pilot.py.

8 chaves totais incluindo revogadas, 8 relatos ativos por par, 64 envelopes na fila, 5 tentativas, validade original, TLS pontual fixado. Revogação elimina relatos recebidos e impede novos envios pelo piloto; itens antigos expiram. Sem descoberta, retransmissão automática, comando remoto ou ação no SO. Distinção de chaves não comprova independência física. Não use ferramentas legadas para modificar os bancos do piloto.

## Gate
0.7.6 homologada localmente: 219 Python, 98 Rust Windows, 94 WSL 2, 60 vetores. 0.7.7: 228 testes Python previstos; regressão, teste visual humano e piloto em dois equipamentos físicos pendentes. WSL não é segundo equipamento físico. Sem instalador assinado.
