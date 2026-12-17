# UIM/SID 0.7.6 — Consolidação operacional

[English](INSTALL.en.md)

Experimental: observação somente leitura do sistema e defesa na camada de aplicação em laboratório isolado. Python 3.9+, Git, Windows para observador/broker. Apache 2.0.

## 1. Atualização e diagnóstico (PowerShell comum)
```powershell
cd "$HOME\Desktop\UIM-SID"
git pull --ff-only origin main
py -3 -B core/uim.py --version
.\windows\start.cmd
```
Esperado: 0.7.6 e 219 testes no ambiente homologado com criptografia opcional instalada. Sem essa dependência, haverá testes ignorados; confira o resultado real. Doctor verifica integridade Git local, canais, DPAPI, TCP e laboratório. Security negado em terminal comum é esperado. Nenhuma assinatura autenticada.

## 2. Sessão integrada
No terminal comum:
```powershell
py -3 -B core/broker.py receive --duration 120
```
Em outro PowerShell explicitamente autorizado como administrador, mesma conta Windows, após revisar código, procedência, intérprete e pasta:
```powershell
cd "$HOME\Desktop\UIM-SID"
py -3 -B core/broker.py send
```
O sensor verifica elevação e acesso Security antes de conectar. Não há chave impressa nem cópia manual. O receptor cria oferta temporária DPAPI em LOCALAPPDATA/UIM-SID-session.dpapi; expira em 120 s, é removida após autenticação ou encerramento normal. Não executar atualização durante sessão. Se houver oferta residual após encerramento forçado, confirme que ambos os processos terminaram e remova somente esse arquivo:
```powershell
Remove-Item -LiteralPath "$env:LOCALAPPDATA\UIM-SID-session.dpapi"
```
O receptor integra eventos Security, System e amostras TCP, consolida heartbeats e encerra após duração configurada (pode exceder por latência de leitura). O sensor termina após desconexão/erro de envio ou Ctrl+C. Resumos medem processos separadamente; não somam picos não simultâneos. DPAPI e HMAC não protegem contra comprometimento da mesma conta, não autenticam identidade do processo pelo SO nem criptografam o tráfego. Não há elevação automática nem serviço permanente. Não altere firewall, UAC ou auditoria. Em produção, código e intérprete elevados precisam de instalação protegida contra escrita comum e verificação de procedência; este clone é experimental.

## 3. Observador independente
```powershell
py -3 -B core/observer.py --duration 120 --human
py -3 -B core/shield_lab.py --demo
py -3 -B core/emergency.py --demo
```
Sem alterações reais; modelos independentes de laboratório. Perfil TCP descritivo em memória; não prova ameaça. Linux mantém entrada journal SSH; macOS JSONL. Sem suporte de firmware. Remoção: encerre processos; nenhum serviço é instalado.

## 4. Protocolo futuro
Veja [EMERGENCY.md](EMERGENCY.md). Nenhuma ação emergencial real é implementada.

## 5. Cooperação offline

Execute `py -3 -B core/cooperative.py demo` para demonstrar autenticação, memória SQLite temporária e rejeição de repetição. O encerramento do Broker agora confirma cada lote e negocia a parada autenticada; ambos os processos precisam estar na 0.7.6. Veja [COOPERATIVE.md](COOPERATIVE.md). A troca real requer configuração explícita de pares, fora do repositório, em diretório privado. Nenhum serviço remoto, comando de bloqueio ou notificação externa é executado.

## 6. Correlação operacional

Doctor inclui `[correlation_lab]`. Broker e observador exibem `[correlation]` ao mudar o estado; Broker também a cada seis lotes. Dados de rede por PID são agregados e descartados, sem identidade de executável. Para incorporar memória cooperativa já existente, exclusivamente no receptor, use `--peer-db CAMINHO_PRIVADO --local-id ROTULO`. O arquivo deve existir. A sobreposição de categorias não prova a mesma origem ou causalidade. Aegis sempre permanece em revisão, sem intervenção. Veja [CORRELATION.md](CORRELATION.md).

## 7. Identidade assimétrica opcional

Veja [TRUST.md](TRUST.md). Para homologação completa instale explicitamente `requirements-trust.txt` e execute `py -3 -B core/doctor.py --self-test --require-trust`. Sem dependência, o núcleo continua operacional e os testes assinados são ignorados, nunca considerados aprovados.

## 8. Transporte seguro

Veja [TRANSPORT.md](TRANSPORT.md). O diagnóstico completo inclui TLS mútuo real em loopback com relatos sintéticos. Não exige segundo equipamento ou administrador. Transporte LAN explicitamente autorizado, sem serviço persistente.

## 9. Central de controle

Execute `.\windows\control.cmd` em terminal comum. Veja [CONTROL.md](CONTROL.md). Histórico opt-in, sem serviço de rede ou intervenção.

[Resiliência e encerramento gerenciado](RESILIENCE.md).

[Fila de continuidade cooperativa](CONTINUITY.md).

[Procedência e manifesto assinado](PROVENANCE.md). Laboratório não equivale a release oficial assinada.

[Laboratório de defesa seletiva](SELECTIVE.md). Recusa real em aplicação loopback, sem bloqueio do SO.

[Fundamentos nativos Rust e conformidade](NATIVE.md). Homologação Rust é separada do Doctor Python.

Console nativo: recompile com `cargo build --release --locked --offline --manifest-path rust/Cargo.toml`, depois `windows/native.cmd`. Veja [roadmap](ROADMAP.md).

[Especificação de laboratório ODP](PROTOCOL.md): opção 3 do console ou `--protocol-conformance`; recompile o executável primeiro.

[Métricas nativas e WSL 2](PORTABILITY.md). Doctor nativo: `cargo run --locked --offline --manifest-path rust/Cargo.toml -- --doctor`.

[Comportamento e confiança](BEHAVIOR.md): `--behavior-conformance`, `--baseline 30`; recompile após atualizar.

[Perfil de borda](EDGE.md): `--edge`, `--edge-benchmark`; recompile após atualizar. Sem instalação em roteador ainda.

[Interoperabilidade](INTEROP.md): `--evidence-lab` e `python -B core/interop.py demo`; recompile antes de executar a ponte.

## Candidata 0.7.7
A main permanece em 0.7.6. Para testar a candidata em ambiente autorizado, consulte o guia abaixo. Regressão local aprovada; piloto físico e avaliação humana pendentes. Não use como proteção de produção.

[Guia da candidata](https://github.com/eusourmr/uim-sid/blob/release/0.7.7-cooperative-pilot/PILOT.md)
