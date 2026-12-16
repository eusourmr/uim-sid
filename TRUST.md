# UIM/SID 0.6.2 — Trusted Immunity
[English](TRUST.en.md)

Módulo opcional Ed25519 via pyca/cryptography; sem algoritmo próprio. Núcleo e HMAC continuam disponíveis sem dependência. Instalação explícita, sem download automático pelo UIM. Chaves de dispositivo independentes; impressão digital SHA-256 com separação de domínio. Chave privada em PKCS#8 criptografado, senha solicitada sem eco, diretório privado fora do repositório. Windows herda ACL; confira permissões. Não compartilhar senha ou chave privada. Não há proteção contra comprometimento da própria conta, TPM, atestação de hardware, assinatura de releases ou certificação pós-quântica.

## Homologação
No PowerShell comum, execute na pasta UIM:
```powershell
py -3 -m pip install --only-binary=:all: -r requirements-trust.txt
py -3 -B core/doctor.py --self-test --require-trust
```
104 testes esperados (85 anteriores + 19 assinados). Sem dependência, doctor padrão informa 19 ignorados, não aprovados. Se não houver wheel compatível, use versão Python suportada pelo fornecedor em ambiente separado; não compile ou eleve automaticamente. Dependência principal fixada, dependências transitivas não travadas por hash; distribuição ainda experimental.

## Uso experimental offline
Em cada equipamento autorizado, gere uma identidade em pasta privada nova:
```powershell
py -3 -B core/trust.py keygen --directory "$env:LOCALAPPDATA\UIM-identity-lab"
```
Compartilhe somente identity.public.json. Verifique a impressão digital completa de 64 caracteres com o operador do outro equipamento por canal independente e confiável, não pelo mesmo arquivo recebido.
```powershell
py -3 -B core/trust.py fingerprint --public CAMINHO_PUBLICO
py -3 -B core/trust.py enroll --local-public PUBLICO_LOCAL --peer-public PUBLICO_PAR --expected IMPRESSAO_CONFIRMADA --db BANCO_PRIVADO
py -3 -B core/trust.py export --private PRIVADO_LOCAL --recipient IMPRESSAO_DESTINO --kind auth.failure --out RELATO_NOVO
py -3 -B core/trust.py import --local-public PUBLICO_LOCAL --db BANCO_PRIVADO --input RELATO_RECEBIDO
py -3 -B core/trust.py status --local-public PUBLICO_LOCAL --db BANCO_PRIVADO
py -3 -B core/trust.py revoke --local-public PUBLICO_LOCAL --db BANCO_PRIVADO --peer IMPRESSAO_REVOGADA
```
Substitua marcadores pelos caminhos ou impressões corretos. Relatos manuais, validade máxima 600 s; transferência autorizada fora do UIM. Assinatura não criptografa dados, não prova veracidade ou independência. Envelope v2 não aceita HMAC v1; banco assinado separado (não use o banco legado). Revogação local persistente remove relatos ativos e impede novo cadastramento da mesma chave; rotação exige nova chave e conferência explícita. Até 256 pares e 256 relatos ativos. SQLite não é armazenamento inviolável; registros apagados podem permanecer em páginas livres. Não existe restauração automática de confiança. Nenhum bloqueio, serviço de rede ou alerta externo. Integração do banco assinado ao Broker/Aegis e procedência de releases permanecem pendentes.
