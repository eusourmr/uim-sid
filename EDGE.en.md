# 0.7.5 — Edge Immunity
[Português (Brasil)](EDGE.md)

Experimental read-only edge profile, no service installation, firewall changes, active discovery, automatic elevation or UIM-generated network traffic. Rust core remains no_std, with no external Cargo dependencies. Not OpenWrt firmware or an installable package; no physical router qualified.

## Deliveries and bounds
- Linux: --edge reads /proc/self/net/dev (up to 32 KiB, up to 64 interfaces including loopback) and /etc/os-release (up to 4 KiB). Aggregate RX/TX bytes, errors and drops, exclude lo, emit no interface names. Cumulative namespace counters; bridges and virtual interfaces may count the same traffic more than once. Not WAN traffic, packet forwarding or attack identification. Error, duplicate name, overflow or invalid format returns null. ID=openwrt is a hint, not attestation, and file is never executed.
- Windows: GetExtendedTcpTable, OWNER_PID_ALL, AF_INET and AF_INET6. Aligned buffer bounded at 256 KiB per family; up to two fill attempts after size query. Count only ESTABLISHED (5); emit no IP, port or PID. Error or excess size returns null. Families are not atomic; total requires both. Existing baseline can now use Windows TCP. FFI limited to adapter; library remains forbid(unsafe_code).
- --edge reports structure sizes of Behavior and PeerLimits via size_of, not total flash/RAM, maximum stack, process memory or firmware size.
- --edge-benchmark runs 10,000 synthetic behavior admissions and summaries and 10,000 synthetic report attempts, records accepted/dropped/limited, execution time and final process sample. No traffic generated, not a real attack test, equivalence benchmark or multi-hour test.
- Fixed conditional compilation of procfs I/O in non-Linux tests; parsers remain tested on other platforms.

## Cooperative limits
Preserve 8 peers, 16 active reports and 4 per peer. Add fixed 60 s window from instance start/reset, 8 attempts per peer and 32 globally. Non-revoked provisioned alias attempts charged before content validation, including invalid and duplicate, until quota exhausted. Already limited peer consumes no additional global quota; unknown and revoked aliases do not consume quota. Bursts possible across window boundary; not packet rate limiting or authentication, does not bound pre-admission cost. Four peers may exhaust global quota. No report grants authority; limits and revocation remain in memory. Do not use alias as authenticated identity. Ed25519 authentication, broker integration, Sybil resistance, persistence, fairness and adversarial evaluation remain gates.

## Qualification
0.7.4: 65/65 tests on Windows and Ubuntu WSL 2; 57 vectors each. Observed peaks: 3932160 bytes Windows (10 samples), 2527232 bytes WSL (30 samples). Not identical workloads. 0.7.5: 78 Rust tests expected Linux/macOS; 82 Windows (4 FFI/parser specific), 60 total vectors (18 governance +22 ODP +20 behavior/trust), 205 Python preserved. Current build and tests pending; no external audit.

## OpenWrt portability
CI includes cargo check aarch64-unknown-linux-musl, aarch64-unknown-linux-gnu and lib thumbv7em-none-eabi. Check does not produce deployable executable. Official SDK choice depends on router release, target/subtarget, architecture and ABI; do not assume glibc Linux binary works with OpenWrt musl. Before installing anything, confirm on own authorized device: uname -m, cat /etc/os-release, cat /proc/meminfo. Do not publish logs with secrets. Use matching SDK/toolchain and verify official download signatures/provenance. First execute in isolated lab without firewall or service changes; measure size, RSS, CPU and availability. No flash or automatic installation script. MIPS/RISC-V under evaluation. WSL does not prove router operation.

References: https://openwrt.org/docs/guide-developer/toolchain/using_the_sdk ; https://learn.microsoft.com/en-us/windows/win32/api/iphlpapi/nf-iphlpapi-getextendedtcptable

## Execution
```bash
cd ~/UIM-SID
git pull --ff-only origin main
cargo test --locked --offline --manifest-path rust/Cargo.toml
cargo build --release --locked --offline --manifest-path rust/Cargo.toml
./rust/target/release/uim-native --doctor
./rust/target/release/uim-native --edge
./rust/target/release/uim-native --edge-benchmark
```
On Windows use PowerShell in existing clone and .\rust\target\release\uim-native.exe with same arguments. Menu 8 profile, 9 synthetic load. Next gates: real security events, independent recovery, authenticated integration, interoperability and physical testing. [Roadmap](ROADMAP.en.md).
