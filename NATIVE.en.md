# UIM/SID 0.7.1 — Native Foundations
[Português (Brasil)](NATIVE.md)

Rust is the architectural destination for the operational core; Python remains executable reference and lab. In this release the Rust governance library uses `no_std`, forbids `unsafe`, uses no heap or external crates. Conformance CLI uses std; not the complete agent. Typed inputs and ten independent reasons (mask 1 coverage, 2 evidence, 4 authorization, 8 recovery, 16 proportionality, 32 scope, 64 remote origin, 128 duration, 256 critical asset, 512 budget). Eligibility means local review only, never actual authorization. Flags are synthetic inputs, not proof of evidence, identity or authority. No enforcement adapter is invoked.

## Qualification
Python: 205 expected tests (197 previous + 8); Rust: 8 expected tests, including 18 shared vectors. Rust compilation, equivalence and resource usage pending. Stable Rust 1.75 or later, Cargo, native linker; Windows MSVC C++ build tools when needed. Official installation: https://rustup.rs/ . No automatic installation by UIM. Cargo dependencies: zero. Cargo.lock tracked; stable toolchain not yet pinned to an exact version.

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

Comparator succeeds only if all 18 rows computed by both programs match reference values. Separate Windows, Linux and macOS CI. No official prebuilt binary or release signature in this version.

## Migration and gates
0.7.2: port lease/rollback cycle and monotonic clock; 0.7.3: read-only native adapters and parity proof; 0.7.4: incremental communication/memory; 0.7.5: differential, adversarial and benchmark tests. 0.8 depends on results, not calendar. Python will not be removed before equivalence, resource measurements and operational verification. Embedded profiles require specific target, platform and budget support; `no_std` does not prove working firmware. Memory goals are not measurements.
