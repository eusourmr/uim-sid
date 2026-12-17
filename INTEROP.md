# 0.7.6 — Interoperability
[English](INTEROP.en.md)

Perfil experimental somente leitura. O núcleo Rust permanece no_std, sem dependências Cargo externas e sem autoridade de intervenção. A ponte de eventos usa Python 3.9+ da biblioteca padrão; não é coletor Event Log/journal integralmente Rust. Não instala serviços, altera permissões ou firewall, abre listeners ou executa decisões de terceiros.

## Evidência agregada
Novo motor separado do Behavior legado: janela fixa de 60 s a partir da primeira observação/reset; três contadores u64 saturantes de falhas, sucessos e mudanças; até 32 aliases de falha com contadores individuais. Repetições não ocupam novos slots. Mudanças têm contador independente de saturação dos aliases. Exceder 32 aliases mantém a contagem total e sinaliza lacuna, mas perde atribuição individual. Não preserva registros brutos nem garante justiça entre aliases; não é trilha forense. Não substitui a janela deslizante anterior. Sequência crescente, relógio não decrescente; recuo trava instância. Limiar experimental de persistência >=5 por alias, distribuição >=12 falhas e >=6 aliases rastreados. Nenhum sinal implica ataque ou autorização.
--evidence-replay aceita TSV sequence TAB at TAB alias TAB kind, até 64 KiB/1024 registros, EOF, um contexto; segundos inteiros, aliases pseudônimos não nulos. Emite agregados da última janela e máximos/sinais observados. --evidence-lab testa 10 mil falhas repetidas seguidas de uma mudança, informa tamanho da estrutura. Não envia tráfego. Não confundir contagem preservada com evidência individual preservada. Menu 10.

## Ponte local
core/interop.py windows: quatro polls do sensor Event Log existente, 2 s entre polls, início no high-water atual (sem replay histórico), PowerShell comum. Security/System podem estar indisponíveis; não elevar privilégios ou alterar ACL. Tempo de chegada monotônico; não usar como tempo original do evento. Falhas sem IP válido geram lacuna e não inventam origem. Mudanças de serviço, firewall e limpeza de auditoria passam como change. Nenhum IP, PID, nome ou XML é emitido. Limite 256 eventos; cobertura sempre parcial ou desconhecida, backlog possível. Não é monitor contínuo. Status de canais e lacunas estão no envelope da ponte, não no agregado Rust.
core/interop.py journal: lê exportação JSONL do journal via stdin, até 256 KiB/256 linhas/16 KiB por linha. Exige um boot, cursores distintos, timestamps monotônicos ordenados; usa apenas falhas SSH reconhecidas pelo normalizador atual. Não verifica autenticidade da exportação, não prova completude. Empty => unknown, agregado null. Para cada batch o alias numérico é atribuído localmente e descartado após execução. A ponte executa apenas o binário release do clone atual com versão correspondente e --evidence-replay, sem shell; comparação de versão não é assinatura. Relatórios de importação nunca concedem autoridade.
```powershell
cd "$HOME\Desktop\UIM-SID"
git pull --ff-only origin main
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo build --release --locked --offline --manifest-path rust/Cargo.toml
.\rust\target\release\uim-native.exe --doctor
.\rust\target\release\uim-native.exe --evidence-lab
py -3 -B core/interop.py demo
py -3 -B core/interop.py windows
py -3 -B core/doctor.py --self-test --require-trust
```
```bash
cd ~/UIM-SID
git pull --ff-only origin main
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo build --release --locked --offline --manifest-path rust/Cargo.toml
./rust/target/release/uim-native --doctor
./rust/target/release/uim-native --evidence-lab
python3 -B core/interop.py demo
set -o pipefail
journalctl -b -n 128 -o json --no-pager _COMM=sshd _COMM=sshd-session | python3 -B core/interop.py journal
```
WSL pode não possuir sshd ou eventos acessíveis; resultado vazio não significa ausência de ameaça. Sem criar logins malsucedidos, instalar SSH ou mudar permissões para testar.

## Interoperabilidade externa
wazuh: JSONL de alerts.json autorizado, aceita id, rule.groups authentication_failed/authentication_failures e data.srcip válido. crowdsec: lista JSON de alertas (cscli alerts list -o json), aceita id, cenário crowdsecurity/ssh-bf ou crowdsecurity/ssh-bf_user-enum, source.scope Ip e ip/value válido. Deduplicação por id dentro do batch; sem persistência, autenticação, conexão a API ou execução de decisions. Apenas contagens de alertas e origens reportadas, nunca transformar events_count em eventos locais, nem misturar múltiplos alvos no motor local. Formatos não reconhecidos ignorados; JSON inválido rejeitado. Integração experimental de importação, não plugin certificado. OCSF/Sigma/STIX/TAXII/CACAO e GUI nativa continuam planejados.
```bash
python3 -B core/interop.py wazuh < alerts.jsonl
python3 -B core/interop.py crowdsec < alerts.json
```
Referências: https://documentation.wazuh.com/current/user-manual/ruleset/ruleset-xml-syntax/rules.html ; https://docs.crowdsec.net/docs/cscli/cscli_alerts_list/ ; https://docs.crowdsec.net/docs/notification_plugins/intro/ ; https://www.freedesktop.org/software/systemd/man/latest/journalctl

## Codificação ODP
Codificação canônica unsigned de laboratório, somente serialização, sem decoder, assinatura, autenticação ou transporte. Tag ASCII de 4 bytes + versão binária 01. IDs 16 bytes, digest 32 bytes, inteiros u64 big-endian exceto duration u16, enums/booleano 1 byte. Ordem:
| Contrato | Tag + versão | Bytes | Campos |
|---|---|---:|---|
| DEE | UIMD + 01 | 118 | id, issuer, recipient, resource, digest, source, issued, expires |
| DAL | UIML + 01 | 191 | session, sequence, authority, resource, evidence_id, evidence_digest, policy, plan, duration, proposed_at, approval_expires |
| DRR | UIMR + 01 | 81 | session, sequence, resource, plan, reason, rollback_reported, probe, result |
DEE source LocalLab=1 LegacyPeer=2; DRR reason Manual=1 Expired=2 Revoked=3 ClockFault=4; rollback_reported false=0 true=1; probe Restored=1 NotRestored=2 Unknown=3; result Restored=1 Failed=2 Unknown=3. Serializar não valida campos ou comprova recuperação. [Protocolo](PROTOCOL.md).

## Qualificação
0.7.5 homologada localmente Windows (82 testes) e Ubuntu WSL 2 (78), 60 vetores cada; pico 4186112/2568192 bytes, respectivamente, em baseline 30. Ensaio legado descartou 9872/10000 eventos; motivou agregação. 0.7.6 prevê 98 testes Rust Windows, 94 Linux/macOS, 219 Python (14 novos); 60 vetores anteriores preservados, mais testes unitários de evidência e layout. CI inclui demo ponte→Rust. Sem homologação atual confirmada. Sem implementação de coletor nativo Rust, recuperação independente ou GUI nesta etapa. Próximo: Cooperative Pilot, autenticação e avaliação real.

## Atualização de qualificação — 17/12/2026
0.7.6: regressão local aprovada, 219 Python, 98 Rust Windows, 94 Rust WSL 2. 0.7.7: 228 Python, 98 Rust Windows, 94 Rust WSL 2; TLS em loopback com dados sintéticos. Não implica cobertura integral, piloto físico ou intervenção no SO.
