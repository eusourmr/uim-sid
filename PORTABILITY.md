# 0.7.3 — Native Portability
[English](PORTABILITY.en.md)

Rust nativo sem dependências Cargo externas, sem Python para execução. Núcleo lógico continua no_std e forbid(unsafe_code); apenas adaptador Windows possui pequena fronteira FFI unsafe documentada. Sem elevação, instalação de serviço, listeners, bloqueios, persistência de telemetria ou comandos remotos.

## Contrato de sensor
JSONL ASCII, schema uim.native.sample.v1. os e arch são plataforma do executável; elapsed_ms tempo monotônico desde início da observação. coverage partial significa ao menos uma métrica disponível, nunca cobertura de segurança completa; unavailable se nenhuma. security_events not_implemented em todas as plataformas. Métricas ausentes são null, não zero. action none, applied false, os_enforcement false. Nenhum IP, PID, nome de processo ou log bruto é emitido.

| Métrica | Linux / WSL | Windows |
|---|---|---|
| resident_bytes | VmRSS do processo | WorkingSetSize do processo |
| peak_resident_bytes | VmHWM | PeakWorkingSetSize |
| cpu_ticks | utime + stime em ticks de /proc/self/stat | null |
| cpu_ms | null | GetProcessTimes, kernel+user em ms cumulativos |
| total_memory_bytes / available_memory_bytes | MemTotal / MemAvailable do kernel, não limite cgroup | null |
| established_tcp4/6/total | /proc/self/net/tcp e tcp6, namespace atual, estado 01 | null |
| wsl_hint | substring microsoft do kernel, indício não atestação | null |

Leituras /proc limitadas a 32 KiB por arquivo pequeno, 256 KiB por tabela TCP, 4 KiB para osrelease. Erro, excesso ou parser inválido → null; total TCP exige ambas famílias. Leitura não é instantâneo atômico; informações de namespace não equivalem à rede do host. RSS e working set são aproximações dependentes do SO, não alocações do núcleo. CPU ticks não equivalem a ms sem frequência do kernel. macOS e outras plataformas: estado unavailable, sem métricas fabricadas.

## Windows (PowerShell comum)
```powershell
cd "$HOME\Desktop\UIM-SID"
git pull --ff-only origin main
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo build --release --locked --offline --manifest-path rust/Cargo.toml
.\rust\target\release\uim-native.exe --doctor
.\rust\target\release\uim-native.exe --observe 10
```

## Linux no WSL 2
Verifique primeiro em PowerShell: wsl --list --verbose. Se não houver distribuição, a instalação oficial wsl --install -d Ubuntu pode exigir administrador e reinicialização. Não modificar configurações de segurança. Na distribuição Ubuntu, instalar Git, compilador/linker e Rust conforme documentação oficial (https://rustup.rs/). Git e build-essential podem ser instalados com sudo apt install git build-essential. Para evitar misturar binários Windows e Linux, usar clone separado dentro do sistema de arquivos Linux.
```bash
cd ~
git clone https://github.com/eusourmr/uim-sid.git UIM-SID
cd UIM-SID
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo build --release --locked --offline --manifest-path rust/Cargo.toml
./rust/target/release/uim-native --doctor
./rust/target/release/uim-native --observe 10
```

Se clone Linux já existir, usar git pull --ff-only origin main em vez de clonar novamente. Não usar sudo para executar o UIM. O WSL 2 executa kernel Linux virtualizado; registrar distribuição, arquitetura e versão WSL. Não confundir com Windows físico, Linux físico ou ARM64/OpenWrt homologados.

## Homologação
38 testes Rust previstos (24 anteriores + 14), 205 Python preservados, 18 vetores de governança e 22 ODP. Doctor Rust verifica os vetores e emite amostra, não executa suíte cargo, não verifica integridade de distribuição e não certifica segurança. --sample gera uma amostra; --observe N aceita 1–30 amostras, pausa 1 s entre amostras. Console opções 4 e 5. CI inclui cargo check para ARM64 Linux e biblioteca thumbv7em-none-eabi; não equivale a link, execução ou teste físico. Sem resultados novos confirmados. Comparação de consumo só válida para carga equivalente, medições de pico, duração e ambiente documentados; não comparar este sampler parcial ao agente Python completo como se fossem equivalentes.

Próximo: Behavior & Trust, eventos normalizados e correlação distribuída. [Roadmap](ROADMAP.md).
