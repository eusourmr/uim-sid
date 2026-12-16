# UIM/SID 0.6.4 — Immunity Control Center
[English](CONTROL.en.md)

Painel nativo Tk, independente do núcleo, sem navegador, servidor HTTP ou framework externo. Abre em terminal comum, atualiza a cada 2 segundos, exibe até quatro sessões recentes separadas e até 100 mudanças recentes. Sessão recente significa relato com amostra nos últimos 90 segundos, não prova de processo ativo nem proteção. Sessões encerradas, antigas ou com relógio futuro não são apresentadas como recentes. Histórico não comprova incidente ou autenticidade de log.

## Uso Windows
Na pasta do projeto:
```powershell
.\windows\control.cmd
```
Clique "Observe 120 s / Observar 120 s" para iniciar uma sessão limitada, somente leitura, sem elevação. Fechar a janela não encerra a sessão já iniciada; termina por duração. Security pode ficar indisponível em terminal comum. Para sessões Broker existentes, acrescente `--history` ao comando receive (não ao send); não eleve o painel. O histórico é voluntário; execução sem opção não grava histórico. Caminho padrão LOCALAPPDATA/UIM-SID/history.db no Windows, ~/.uim-sid/history.db nos demais. Consulte e proteja as permissões da pasta. A interface pode usar `--history CAMINHO` para selecionar outra base. Alternativa sem Tk: `py -3 -B core/dashboard.py --json`.

## Limites e privacidade
SQLite guarda até 16 resumos de sessões e 512 eventos de ciclo de vida/mudança de estado, com retenção de 7 dias (limpeza ao gravar; registros expirados são ocultados ao ler). Limite de 1024 páginas SQLite, depende do tamanho da página. Não guarda IP, logs brutos, nomes de usuário, PID, chave privada, impressões digitais ou conteúdo de evidência. Armazena categorias, estados, contagens agregadas e consumo de recursos. O painel lê somente metadados permitidos, não altera banco; botão de observação é ação explícita de início de outro processo. Falha de histórico não autoriza contenção. Dados antigos podem permanecer em páginas livres; não é apagamento seguro. Banco não é inviolável. Não há exportação externa, fila de envio persistente, edição de política, alertas externos, intervenção ou recuperação real.

## Homologação
`py -3 -B core/doctor.py --self-test --require-trust` — 134 testes esperados; histórico temporário demonstra início, deduplicação e encerramento. Interface Tk requer teste visual local separado. Métricas são amostras por processo, não benchmark simultâneo. Assinatura de release, serviço protegido, transporte físico entre dispositivos, fila persistente e testes prolongados permanecem pendentes.
