# UIM/SID 0.7.1 — Native Foundations
[English](NATIVE.en.md)

Rust é o destino arquitetural do núcleo operacional; Python permanece como referência executável e laboratório. Nesta versão a biblioteca Rust de governança usa `no_std`, proíbe `unsafe`, não usa heap ou crates externos. A CLI de conformidade usa std; não é o agente completo. Entradas tipadas e dez motivos independentes (máscara 1 cobertura, 2 evidência, 4 autorização, 8 recuperação, 16 proporcionalidade, 32 escopo, 64 origem remota, 128 duração, 256 ativo crítico, 512 orçamento). Elegibilidade significa apenas revisão local, jamais autorização efetiva. Flags são dados sintéticos, não comprovação de evidência, identidade ou autoridade. Nenhum adaptador de contenção é acionado.

## Homologação
Log Windows local da 0.7.1 original: 205 testes Python e 8 Rust aprovados, 18 vetores equivalentes e release compilada. Revisão do console: 9 testes Rust previstos; requalificação pendente. Benchmarks pendentes. Toolchain estável Rust 1.75 ou posterior, Cargo, linker nativo; no Windows MSVC, ferramentas C++ de compilação quando necessárias. Instalação oficial: https://rustup.rs/ . Nenhuma instalação automática pelo UIM. Dependências Cargo: zero. Cargo.lock versionado; toolchain estável ainda não fixada por versão exata.

```powershell
cd "$HOME\Desktop\UIM-SID"
git pull --ff-only origin main
py -3 -B core/doctor.py --self-test --require-trust
rustc --version
cargo --version
cargo test --locked --offline --manifest-path rust/Cargo.toml
py -3 -B conformance/check.py
cargo build --release --locked --offline --manifest-path rust/Cargo.toml
.\rust\target\release\uim-native.exe --version
```

O comparador só retorna sucesso se as 18 linhas calculadas pelos dois programas corresponderem aos valores de referência. CI separado para Windows, Linux e macOS. Nenhum binário pré-compilado oficial ou assinatura de release nesta versão.

## Console e roadmap

Recompile após atualizar e execute `./rust/target/release/uim-native.exe` ou `windows/native.cmd` no Windows. Sem argumentos abre menu local quando entrada e saída são terminais; execução redirecionada imprime estado e termina. `--status`, `--help`, `--version`, `--conformance` são não interativos; `--conformance` preserva suas linhas legíveis por máquina. Não é interface gráfica; GUI Python existente continua em `windows/control.cmd`. Veja [roadmap completo](ROADMAP.md).

## 0.7.2 — Open Defensive Protocol
24 testes Rust previstos; 22 vetores ODP e 18 de governança. Veja [especificação](PROTOCOL.md). Opção 3 executa laboratório ODP. Build atual ainda não homologada.

## 0.7.3 — Native Portability
38 testes Rust previstos; 0.7.2 aprovada em 24 Rust, 205 Python e 40 vetores no Windows local. Métricas nativas e WSL 2: [guia de portabilidade](PORTABILITY.md). Nova build a homologar.

## 0.7.4 — Behavior & Trust
65 testes Rust previstos, 57 vetores totais. 0.7.3 aprovada em 38 testes e 40 vetores localmente Linux WSL 2. Veja [guia comportamental](BEHAVIOR.md). Sensor nativo Windows a homologar. Nova build não homologada.

## 0.7.5 — Edge Immunity
0.7.4 homologada localmente Windows e Linux WSL 2 (65 testes e 57 vetores em cada). 0.7.5 acrescenta perfil de borda somente leitura, TCP Windows, limites de taxa cooperativos e carga sintética; 78 testes previstos Linux/macOS, 82 Windows, 60 vetores. [Guia de borda](EDGE.md). Build atual e homologação física OpenWrt pendentes. Admissão autenticada, eventos de segurança nativos e recuperação independente continuam gates.

## 0.7.6 — Interoperability
0.7.5 homologada localmente (82 Windows, 78 WSL 2; 60 vetores cada). Agregação limitada de evidências, ponte Python→Rust, importação restrita Wazuh/CrowdSec e serialização ODP sem assinatura. 98/94 testes Rust e 219 Python previstos; 60 vetores preservados. [Guia](INTEROP.md). Coleta de segurança integralmente Rust, recuperação independente, GUI nativa, mapeamentos padronizados, transporte autenticado e validação física de borda continuam gates. Superioridade de mercado não comprovada.
