# UIM Core 0.2.0 — Instalação e validação
[English](INSTALL.en.md)

**Experimental; somente observação.** Não altera firewall, não bloqueia, não instala serviço, não inicia automaticamente, não exige acesso à nuvem. O código está público; licença definitiva pendente.

## Requisitos
Python 3.9+; Git opcional se baixar ZIP. Linux com systemd/journald e OpenSSH para o adaptador de logs real. Windows/macOS: apenas entrada JSONL normalizada nesta versão. Não instalar diretamente em firmware, roteadores ou firewalls fechados.

## 1. Obter
Baixe https://github.com/eusourmr/uim-sid/archive/refs/heads/main.zip e extraia, ou:
```sh
git clone https://github.com/eusourmr/uim-sid.git
cd uim-sid
```
No ZIP, abra a pasta extraída uim-sid-main. Execute os comandos dentro dela. O ZIP da branch main muda ao longo do tempo; confira a versão.

## 2. Verificar versão e testar (Linux/macOS)
```sh
python3 core/uim.py --version
python3 -m unittest discover -s core -v
python3 core/uim.py < core/demo.jsonl
```
Resultado esperado: 0.2.0, oito testes OK, quatro decisões observe e uma alert, todas action=none. Os exemplos são sintéticos, não são ataques reais.

Windows (PowerShell):
```powershell
py -3 core/uim.py --version
py -3 -m unittest discover -s core -v
Get-Content core/demo.jsonl | py -3 core/uim.py
```

## 3. Observar SSH em Linux (equipamento autorizado)
Em um Linux de laboratório com OpenSSH e journald, abra um terminal:
```sh
journalctl -n 0 -f -o json _COMM=sshd + _COMM=sshd-session | python3 core/uim.py --input journal --alerts-only
```
Se não houver permissão de leitura, e apenas quando autorizado, use sudo somente no journalctl:
```sh
sudo journalctl -n 0 -f -o json _COMM=sshd + _COMM=sshd-session | python3 core/uim.py --input journal --alerts-only
```
Não execute Python como root. A disponibilidade dos campos e padrões depende da versão e configuração do OpenSSH/journald. Nenhuma saída pode significar ausência de eventos reconhecidos ou falta de visibilidade; não significa que o equipamento esteja protegido. Não exponha SSH à internet para testar. Use apenas laboratório e eventos sintéticos. Ctrl+C encerra o observador.

## 4. Interpretar
O núcleo conta até cinco falhas SSH explícitas da mesma origem em 60 segundos pelo tempo monotônico de chegada, não pelo timestamp do evento. A quinta e as seguintes dentro da janela emitem alert; o contador satura em cinco. Entrada normalizada: schema=uim.event.v1, type=auth.failure, source=endereço IP. O resultado inclui code, message (en/pt-BR), action=none, source_alias (HMAC com chave efêmera por processo), count e capacity_eviction. O alias não é anonimização absoluta. Não imprime IP nem texto bruto. Mantém até 1.024 origens, descarta estado antigo sob pressão e limita registros de entrada a 16 KiB. A perda de estado e dados pode produzir falsos negativos. Alertas não comprovam invasão, não são autenticados e não autorizam contenção. Não há validação de integridade do sensor.

## 5. Encerrar e remover
Ctrl+C; apague a pasta extraída se não precisar mais. Não há serviço, configuração de firewall, credencial nem pacote instalado pelo UIM. Não persiste dados por padrão; se redirecionar saída a arquivo, proteja-o e limite retenção.

## 6. Antes de uso permanente
Verificar testes, medir consumo e falsos positivos, conferir cobertura real e permissões de log. Não usar como substituto de firewall, atualização, MFA ou monitoramento existente. Não há suporte produtivo, integração Windows nativa, gateway, firmware ou imunidade coletiva ainda. Próxima etapa: adaptadores e validação de contenção reversível em laboratório.
