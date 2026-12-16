# UIM Aegis — Emergency protocol (proposal)

[Português (Brasil)](EMERGENCY.md)

Goal: limit harm without turning defense into downtime. No automatic global shutdown policy. Future enforcement only on owned/authorized assets under local policy.

States: normal → investigate (isolated signal, blind sensor or uncertain evidence) → recommend scoped isolation (corroborated independent evidence, bounded asset) → critical review (essential asset, incomplete visibility or broad impact) → validated recovery. Segment interruption requires explicit authority and continuity plan; power-off is last resort. Never indiscriminately interrupt medical, industrial, emergency systems, intact backups, management or recovery channels. Per-asset policy, dependencies, authorization, expiration/review, tested rollback and independent management channel. Expiration must not reopen a confirmed compromised asset without review; rollback failures require human escalation.

Preserve evidence with restricted access, time, origin, integrity and limited retention; do not erase logs or files. Alert authorized responders over an independent channel without spreading raw data, secrets or unverified indicators. Future cooperation: signed messages, limited validity, revocation, source reputation and local verification; external signals never order another device to block. Prevent denial of service induced by false alerts and notification storms. Gradually reopen after eradication, verification and approval. The emergency.py model is synthetic: distinct categories do not establish actual independence. It does not control a firewall, send real notifications or make production decisions.

References: NIST SP 800-61r3 (https://csrc.nist.gov/pubs/sp/800/61/r3/final); CISA StopRansomware (https://www.cisa.gov/stopransomware/ransomware-guide).
