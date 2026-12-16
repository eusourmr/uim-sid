# UIM/SID 0.4.0 — Instalação e validação

[English](INSTALL.en.md)

**Experimental, somente observação.** Licença [Apache 2.0](LICENSE). Não altera configurações, não bloqueia, não instala serviço, não pede elevação automática e não envia telemetria. Python 3.9+ e Git para atualização e comparação de integridade. Windows é a plataforma do novo observador; Linux mantém o adaptador SSH, macOS mantém a entrada JSONL. Não instalar em roteadores/firewalls fechados.

## 1. Atualizar em PowerShell normal

Se já possui o clone:
```powershell
cd "$HOME\Desktop\UIM-SID"
git pull --ff-only origin main
py -3 -B core/uim.py --version
py -3 -B -m unittest discover -s core -v
```
Se ainda não possui, clone em uma pasta nova, sem excluir arquivos existentes:
```powershell
cd "$HOME\Desktop"
git clone https://github.com/eusourmr/uim-sid.git UIM-SID
cd UIM-SID
```
Resultado esperado: 0.4.0 e 24 testes aprovados. Não confundir o resultado esperado com homologação já realizada.

## 2. Diagnóstico nativo (não elevado)

```powershell
py -3 -B core/observer.py --once
```
Ou apresentação legível:
```powershell
.\windows\start.cmd --once --human
```
O observador usa as APIs de eventos e TCP do Windows sem PowerShell na leitura. A sessão começa sem reprocessar o histórico. O acesso ao canal Security pode ser negado; System pode continuar acessível. Campos de erro numéricos são informados quando disponíveis. ready indica acesso, não cobertura de todos os eventos. Compare a memória do processo Python com a do diagnóstico anterior apenas como referência de processos distintos.

## 3. Observação contínua (não elevado)

```powershell
.\windows\start.cmd --human
```
Ctrl+C encerra. A cada ciclo de aproximadamente cinco segundos há amostra TCP IPv4+IPv6 estabelecida, quando disponível, e dados de CPU/memória do processo observador. Não identifica cada conexão, não inspeciona tráfego, não classifica anomalias como ataques. A linha de base descritiva usa até 30 amostras anteriores, com aquecimento de 12; não persiste e não toma decisões. A latência depende das consultas. Falhas e lacunas são reportadas, mas nem toda perda/reset pode ser detectada. A contenção continua simulada e action=none. O contador de autenticação usa tempo de chegada, até cinco falhas em 60 segundos por padrão, não horário do evento.

## 4. Verificação isolada do sensor Security

Antes de executar código elevado, revise a origem e o código, verifique a referência local e confirme a autorização. Em PowerShell administrativo, apenas para uma consulta isolada do sensor:
```powershell
cd "$HOME\Desktop\UIM-SID"
py -3 -B core/windows_native.py --once
```
Esperado: ready para Security e System e heartbeat. Não execute o observador inteiro elevado: ele recusa essa condição. Nenhum serviço, IPC privilegiado ou delegação automática de permissões está implementado; o teste isolado não concede acesso permanente ao observador comum. O sensor isolado em modo contínuo pode emitir IP de origem; não compartilhe dados brutos.

## 5. Integridade e atualizações

O observador compara arquivos de execução com SHA-256 da referência Git local HEAD (normalizando CRLF/LF), ou commit local informado por --reference HASH. Uma divergência bloqueia a inicialização; indisponibilidade é reportada, mas não bloqueia observação. Não é assinatura digital, não atesta a procedência do HEAD nem protege contra comprometimento do próprio verificador. O .gitignore evita falsos alertas do cache Python. Compare hashes com uma referência obtida por canal confiável.

Consulta remota opcional, sem instalar:
```powershell
py -3 -B core/observer.py --check-update --human
```
A consulta explícita ao GitHub compara os commits; different não significa necessariamente que o remoto seja mais novo. Não baixa nem executa atualizações automaticamente.

## 6. Regressão e Linux

Windows:
```powershell
Get-Content core/demo.jsonl | py -3 -B core/uim.py --simulate
```
Quatro observe e um alert, nenhuma ação. Linux com systemd e OpenSSH:
```sh
python3 -B -m unittest discover -s core -v
journalctl -n 0 -f -o json _COMM=sshd + _COMM=sshd-session | python3 -B core/uim.py --input journal --alerts-only
```
Use apenas logs autorizados. O sensor legado PowerShell continua disponível; não é necessário para o novo observador.

## 7. Limites e remoção

IDs observados: Security 4625, 4946–4948 e 1102; System 7040 e 7045. Mudanças não comprovam invasão; falhas sem IP válido são incertas. A disponibilidade depende de auditoria/permissões e do provedor de eventos. Não modifique a auditoria nem exponha serviços para testar. Não há proteção operacional, bloqueio real, assinatura de releases, integração de gateway ou suporte a firmware. Os testes sintéticos não comprovam eficácia. Para remover, encerre o processo; não há serviço instalado. Não compartilhe relatórios sem revisar dados e caminhos.
