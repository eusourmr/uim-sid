# 0.7.3 — Native Portability
[Português (Brasil)](PORTABILITY.md)

Native Rust with no external Cargo dependencies, no Python required to run. Logical core remains no_std and forbid(unsafe_code); only Windows adapter has a narrow documented unsafe FFI boundary. No elevation, service installation, listeners, blocking, telemetry persistence or remote commands.

## Sensor contract
ASCII JSONL, schema uim.native.sample.v1. os and arch are executable platform; elapsed_ms monotonic time since observation started. coverage partial means at least one metric available, never complete security coverage; unavailable if none. security_events not_implemented on all platforms. Missing metrics are null, not zero. action none, applied false, os_enforcement false. No IP, PID, process name or raw log emitted.

| Metric | Linux / WSL | Windows |
|---|---|---|
| resident_bytes | Process VmRSS | Process WorkingSetSize |
| peak_resident_bytes | VmHWM | PeakWorkingSetSize |
| cpu_ticks | utime + stime in /proc/self/stat ticks | null |
| cpu_ms | null | GetProcessTimes, cumulative kernel+user ms |
| total_memory_bytes / available_memory_bytes | Kernel MemTotal / MemAvailable, not cgroup limit | null |
| established_tcp4/6/total | /proc/self/net/tcp and tcp6, current namespace, state 01 | null |
| wsl_hint | microsoft kernel substring, hint not attestation | null |

Procfs reads bounded to 32 KiB per small file, 256 KiB per TCP table, 4 KiB for osrelease. Error, overflow or invalid parser → null; TCP total requires both families. Reads are not atomic; namespace metrics are not host network metrics. RSS and working set are OS-dependent approximations, not core allocations. CPU ticks are not ms without kernel frequency. macOS and other platforms: unavailable, no fabricated metrics.

## Windows (ordinary PowerShell)
```powershell
cd "$HOME\Desktop\UIM-SID"
git pull --ff-only origin main
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo build --release --locked --offline --manifest-path rust/Cargo.toml
.\rust\target\release\uim-native.exe --doctor
.\rust\target\release\uim-native.exe --observe 10
```

## Linux on WSL 2
Check from PowerShell: wsl --list --verbose. If no distribution is installed, official wsl --install -d Ubuntu may require administrator and restart. Do not change security settings. In Ubuntu install Git, compiler/linker and Rust per official documentation (https://rustup.rs/). Git and build-essential can be installed with sudo apt install git build-essential. Use a separate clone inside the Linux filesystem to avoid mixing Windows and Linux binaries.
```bash
cd ~
git clone https://github.com/eusourmr/uim-sid.git UIM-SID
cd UIM-SID
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo build --release --locked --offline --manifest-path rust/Cargo.toml
./rust/target/release/uim-native --doctor
./rust/target/release/uim-native --observe 10
```

If Linux clone exists, use git pull --ff-only origin main instead of cloning again. Do not run UIM with sudo. WSL 2 runs a virtualized Linux kernel; record distro, architecture and WSL version. Not equivalent to physical Windows, physical Linux or qualified ARM64/OpenWrt.

## Qualification
38 Rust tests expected (24 previous + 14), 205 Python preserved, 18 governance and 22 ODP vectors. Rust doctor verifies vectors and emits sample; does not run cargo test, verify distribution integrity or certify security. --sample emits one sample; --observe N accepts 1–30 samples, sleeps 1 s between samples. Console options 4 and 5. CI includes cargo check for ARM64 Linux and thumbv7em-none-eabi library; not linking, execution or physical testing. No new confirmed results. Resource comparison requires equivalent workload, peak measurements, duration and documented environment; do not compare partial sampler to full Python agent as equivalent.

Next: Behavior & Trust, normalized events and distributed correlation. [Roadmap](ROADMAP.en.md).
