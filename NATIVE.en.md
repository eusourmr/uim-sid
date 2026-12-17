# UIM/SID 0.7.1 — Native Foundations
[Português (Brasil)](NATIVE.md)

Rust is the architectural destination for the operational core; Python remains executable reference and lab. In this release the Rust governance library uses `no_std`, forbids `unsafe`, uses no heap or external crates. Conformance CLI uses std; not the complete agent. Typed inputs and ten independent reasons (mask 1 coverage, 2 evidence, 4 authorization, 8 recovery, 16 proportionality, 32 scope, 64 remote origin, 128 duration, 256 critical asset, 512 budget). Eligibility means local review only, never actual authorization. Flags are synthetic inputs, not proof of evidence, identity or authority. No enforcement adapter is invoked.

## Qualification
Local Windows log for original 0.7.1: 205 Python and 8 Rust tests passed, all 18 vectors matched, release built. Console revision: 9 Rust tests expected; requalification pending. Resource benchmarks pending. Stable Rust 1.75 or later, Cargo, native linker; Windows MSVC C++ build tools when needed. Official installation: https://rustup.rs/ . No automatic installation by UIM. Cargo dependencies: zero. Cargo.lock tracked; stable toolchain not yet pinned to an exact version.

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

## Console and roadmap

Rebuild after updating, then run `./rust/target/release/uim-native.exe` or `windows/native.cmd` on Windows. No arguments opens a local terminal menu when stdin and stdout are terminals; redirected execution prints status and exits. `--status`, `--help`, `--version`, `--conformance` are noninteractive; `--conformance` preserves its machine-readable rows. This is not a graphical interface; the existing Python GUI is still `windows/control.cmd`. See [full roadmap](ROADMAP.en.md).

## 0.7.2 — Open Defensive Protocol
24 Rust tests expected; 22 ODP vectors plus 18 governance vectors. See [specification](PROTOCOL.en.md). Console option 3 runs the ODP lab. Current build not yet qualified.

## 0.7.3 — Native Portability
38 Rust tests expected; 0.7.2 passed 24 Rust, 205 Python and all 40 vectors locally on Windows. Native metrics and WSL 2: [portability guide](PORTABILITY.en.md). New build unqualified.

## 0.7.4 — Behavior & Trust
65 Rust tests expected, 57 total vectors. 0.7.3 passed 38 tests and 40 vectors locally in Linux WSL 2. See [behavior guide](BEHAVIOR.en.md). Windows native sensor qualification pending. New build not qualified.

## 0.7.5 — Edge Immunity
0.7.4 qualified locally in Windows and Linux WSL 2 (65 tests each, 57 vectors each). 0.7.5 adds read-only edge profile, Windows TCP, cooperative rate limits and synthetic load; 78 tests expected on Linux/macOS, 82 Windows, 60 vectors. [Edge guide](EDGE.en.md). Current build and physical OpenWrt qualification pending. Authenticated admission, native security events and independent recovery remain gates.

## 0.7.6 — Interoperability
0.7.5 locally qualified (82 Windows, 78 WSL 2; 60 vectors each). Adds bounded aggregate evidence, Python-to-Rust event bridge, restricted Wazuh/CrowdSec imports and unsigned ODP serialization. 98/94 Rust tests and 219 Python expected; 60 vectors retained. [Guide](INTEROP.en.md). Native Rust security event collection, independent recovery, native GUI, standardized mappings, authenticated transport and physical edge validation remain gates. No market superiority established.
