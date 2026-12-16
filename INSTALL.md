# UIM/SID 0.5.0 — instalação e validação
[English](INSTALL.en.md)

Experimental, somente observação e laboratório em memória. Apache 2.0. Python 3.9+ e Git. Sem bloqueio real, serviço permanente, elevação automática, telemetria ou dependências externas.

## 1. Atualizar (PowerShell normal)
```powershell
cd "$HOME\Desktop\UIM-SID"
git pull --ff-only origin main
py -3 -B core/uim.py --version
py -3 -B -m unittest discover -s core -v
```
Esperado: 0.5.0 e 38 testes. Se não tiver o clone, use git clone https://github.com/eusourmr/uim-sid.git UIM-SID em uma pasta nova.

## 2. Observação e benchmark
```powershell
py -3 -B core/observer.py --once --human
py -3 -B core/observer.py --duration 120 --human
```
O observador recusa elevação. Usa APIs nativas, contagem TCP, memória do processo, CPU após cinco segundos, resumo final e perfil descritivo de até 30 amostras anteriores (aquecimento de 12). Desvio acima/abaixo do intervalo não é ameaça. Não persiste perfil. Ctrl+C encerra. A opção --check-update consulta explicitamente o GitHub, não instala nada.

## 3. Broker local (duas janelas)
Revise código e origem antes de executar qualquer sensor elevado. Em uma janela normal, execute:
```powershell
py -3 -B core/broker.py receive
```
O receptor mostra um segredo aleatório de sessão, não compartilhe nem cole em conversas ou comandos. Em outra janela PowerShell autorizada como administrador, na mesma pasta, execute:
```powershell
py -3 -B core/broker.py send
```
Digite/cole o segredo apenas no prompt oculto do sensor. O sensor lê apenas Security e envia eventos normalizados ao receptor. O receptor roda sem elevação; o observador normal pode continuar em terceira janela para System/TCP. A porta 48157 é ligada exclusivamente a 127.0.0.1; autenticação mútua HMAC, sequência e limites de tamanho, sem comandos remotos, sem criptografia de conteúdo, sem identidade de SO autenticada. Segredo válido para uma sessão; não há reconexão automática. Timeout ou desconexão encerra e sinaliza lacuna; Ctrl+C encerra ambas as janelas. Não compartilhe o segredo nem logs brutos. Não há serviço privilegiado permanente, delegação automática ou painel unificado. O código elevado deve partir de pasta e intérprete confiáveis; a comparação Git local não prova origem. Não altere auditoria nem firewall para testar.

## 4. Laboratório de contenção
```powershell
py -3 -B core/shield_lab.py --demo
```
Demonstra concessão e reversão simuladas, apenas IPs de documentação, até 60 s e 16 concessões. Nenhuma regra real ou conexão é alterada. action=none, applied=false. Modelo ainda não conectado automaticamente às decisões.

## 5. Limites
Comparação SHA-256 com Git local normaliza CRLF/LF; não verifica assinatura. A indisponibilidade bloqueia o broker; o observador somente reporta. Eventos Security 4625, 4946–4948, 1102 e System 7040/7045 dependem de acesso e auditoria; inicialização ignora histórico. Falhas/lacunas não cobrem todas as perdas possíveis. Os testes sintéticos não demonstram proteção efetiva. Linux: adaptador SSH via journalctl -n 0 -f -o json _COMM=sshd + _COMM=sshd-session | python3 -B core/uim.py --input journal --alerts-only. macOS: JSONL. Sem suporte de produção ou firmware. Para remover, encerre processos; não há serviço instalado.
