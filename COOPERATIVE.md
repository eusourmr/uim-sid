# UIM/SID — Cooperative Immunity 0.6.0
[English](COOPERATIVE.en.md)

A primeira implementação é offline e voluntária. Pares com identificadores pseudônimos e segredo HMAC de 256 bits provisionado por operador; cada envelope é destinado a um par, tem ID aleatório, categoria permitida, origem operator_reported, emissão e validade de até 600 segundos. Não contém comandos, IPs, logs, nomes de usuário ou dados brutos. Autenticação prova posse de segredo compartilhado, não assinatura assimétrica, identidade do SO nem autenticidade da observação. Categorias/pares distintos não comprovam independência. Não há integração automática com sensores ou Aegis.

## Demonstração local
`py -3 -B core/cooperative.py demo`
O primeiro envelope é aceito, o repetido é rejeitado como duplicado; SQLite temporário é removido. A memória real guarda apenas remetente pseudônimo, ID, categoria, validade e relógio máximo; 256 entradas ativas, recusa novas quando cheia, expiração e proteção básica contra retrocesso de relógio enquanto o banco permanecer íntegro. Limite de 512 páginas SQLite (tamanho depende da página); não garante segurança contra alteração local do banco. Metadados persistem até expiração e podem permanecer em páginas livres; não é apagamento seguro.

## Troca experimental entre dois computadores autorizados
Use uma pasta privada fora do repositório, protegida por permissões do sistema. Exemplo Windows, execute sem administrador:
```powershell
py -3 -B core/cooperative.py pair-create device-a device-b --directory "$env:LOCALAPPDATA\UIM-pair-lab"
```
Distribua device-b.json privadamente ao operador B, preserve device-a.json com A e remova cópias excedentes de forma adequada. Os dois arquivos contêm a mesma chave em texto; não envie em chat, não versione, não use em produção. No Windows, as permissões são herdadas da pasta pai; confira ACL antes da criação. O segredo não é exibido. Não existe provisionamento remoto, PKI, rotação ou revogação automática; encerre o uso e elimine arquivos antigos dos dois lados para revogar manualmente. Não reutilize chaves em outros pares.

Em A, na pasta do UIM, com caminho privado existente:
```powershell
py -3 -B core/cooperative.py export --pair "$env:LOCALAPPDATA\UIM-pair-lab\device-a.json" --kind auth.failure --out "$env:LOCALAPPDATA\report-a.json"
```
A categoria é um relato manual, não uma detecção. Transfira apenas report-a.json por canal autorizado e protegido. Em B, coloque device-b.json e report-a.json em sua pasta privada, e execute:
```powershell
py -3 -B core/cooperative.py import --pair "$env:LOCALAPPDATA\device-b.json" --input "$env:LOCALAPPDATA\report-a.json" --db "$env:LOCALAPPDATA\uim-memory-b.db"
py -3 -B core/cooperative.py status --local device-b --db "$env:LOCALAPPDATA\uim-memory-b.db"
```
O relatório expira rapidamente; mantenha relógios sincronizados. Importar repetidamente não aumenta a contagem. A memória deve permanecer íntegra e privada. Status apenas recomenda revisão local; não cria regras, bloqueios nem envia mensagens. Revogação de um par não remove retroativamente metadados já aceitos; eles expiram.

## Roadmap
Identidade assimétrica e provisionamento protegido, transporte seguro autenticado, revogação, correlação com evidências locais verificadas, prevenção de tempestades, integração controlada com Aegis, testes adversariais, isolamento seletivo com plano de recuperação. Nenhum alerta remoto autoriza intervenção.
