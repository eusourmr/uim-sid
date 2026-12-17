# Strategic positioning — evidence over claims
[Português (Brasil)](POSITIONING.md)

Wazuh already supports stateful active response and rollback; CrowdSec already supports behavior-based detection, leaky-bucket scenarios, distributed decisions and remediation; CACAO defines structured security playbooks. These capabilities are not UIM inventions. UIM's hypothesis is a portable local authority boundary coupling bounded action, evidence and separately verified recovery, without delegating authority to peers. No claim of market leadership, novelty or production superiority is established. 

| Area | Current evidence | Proof gate |
|---|---|---|
| DAL/DEE/DRR | Specification and logical profile qualified in 0.7.2; no production credential yet. | Canonical encoding, signatures, authenticated local authorization, revocation and durable replay. |
| Recovery | Logical receipt distinguishes failure and unknown. | Independent availability probe, watchdog, restart and power failure. |
| Behavior | Bounded engine and local replay 0.7.4, experimental thresholds. | Benign/adversarial corpus, precision/recall, false positives, latency, real sensors. |
| Trust | Logical quotas and in-memory revocation; Python Ed25519/TLS preserved. | Integrate authentication, rate quotas, source diversity and poisoning tests. |
| Edge | WSL 2 x64 qualified 0.7.3; peak RSS 2.40 MiB, partial sampler. | Physical OpenWrt, ARM64, equivalent workload resources, latency and availability. |
| Interoperability | Proposed mappings, no certified integration. | Wazuh/CrowdSec adapter, OCSF/Sigma events and STIX/TAXII intelligence, CACAO. |
| Mirage | Planned research, no execution. | Owned isolated lab, measure delay and false positives; no retaliation. |
| Assurance | Local tests; inventory is not official signature. | Closed inventory, signed distribution, independent review, authorized pilot. |

## Reference documentation and evaluation
Compare identical workloads, not partial samplers against full agents. Report false positives, recall, processing latency, memory peak, recovery verification, peer-poisoning impact, availability and unsupported scope. Do not rank without measurements. No external assessment yet.

- Wazuh: https://documentation.wazuh.com/current/user-manual/capabilities/active-response/types-of-active-response.html
- CrowdSec: https://docs.crowdsec.net/docs/log_processor/scenarios/intro/
- CrowdSec: https://docs.crowdsec.net/docs/concepts/
- OASIS CACAO: https://www.oasis-open.org/tc-cacao/

## 0.7.5 update
0.7.4 passed 65 tests and 57 vectors in each of Windows and WSL 2. [Edge profile](EDGE.en.md) adds in-memory fixed-window admission rate quotas and a bounded synthetic benchmark; not authenticated rate limiting or physical router validation. Windows baseline now has TCP input when available. No market superiority established.

## 0.7.6 — Interoperability
0.7.5 locally qualified (82 Windows, 78 WSL 2; 60 vectors each). Adds bounded aggregate evidence, Python-to-Rust event bridge, restricted Wazuh/CrowdSec imports and unsigned ODP serialization. 98/94 Rust tests and 219 Python expected; 60 vectors retained. [Guide](INTEROP.en.md). Native Rust security event collection, independent recovery, native GUI, standardized mappings, authenticated transport and physical edge validation remain gates. No market superiority established.
