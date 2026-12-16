# UIM/SID 0.7.1 — Native Foundations
[English](NATIVE.en.md)

Rust é o destino arquitetural do núcleo operacional; Python permanece como referência executável e laboratório. Nesta versão a biblioteca Rust de governança usa `no_std`, proíbe `unsafe`, não usa heap ou crates externos. A CLI de conformidade usa std; não é o agente completo. Entradas tipadas e dez motivos independentes (máscara 1 cobertura, 2 evidência, 4 autorização, 8 recuperação, 16 proporcionalidade, 32 escopo, 64 origem remota, 128 duração, 256 ativo crítico, 512 orçamento). Elegibilidade significa apenas revisão local, jamais autorização efetiva. Flags são dados sintéticos, não comprovação de evidência, identidade ou autoridade. Nenhum adaptador de contenção é acionado.

## Homologação
Python: 205 testes previstos (197 anteriores + 8); Rust: 8 testes previstos, incluindo 18 vetores compartilhados. Compilação, equivalência e uso de recursos Rust pendentes. Toolchain estável Rust 1.75 ou posterior, Cargo, linker nativo; no Windows MSVC, ferramentas C++ de compilação quando necessárias. Instalação oficial: https://rustup.rs/ . Nenhuma instalação automática pelo UIM. Dependências Cargo: zero. Cargo.lock versionado; toolchain estável ainda não fixada por versão exata.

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

## Migração e gates
0.7.2: portar ciclo de concessão/reversão e relógio monotônico; 0.7.3: adaptadores nativos somente leitura e prova de paridade; 0.7.4: comunicação/memória incremental; 0.7.5: testes diferenciais, adversariais e benchmarks. A 0.8 dependerá de resultados, não de calendário. Python não será removido antes da equivalência, medidas de consumo e verificação operacional. Perfis embarcados exigirão suporte de alvo, plataforma e orçamento específicos; `no_std` não comprova firmware funcional. Metas de memória ainda não são medições.
