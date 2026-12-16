# UIM/SID — Cooperative Immunity 0.6.0
[Português (Brasil)](COOPERATIVE.md)

Initial implementation is offline and opt-in. Pairs use pseudonymous identifiers and an operator-provisioned 256-bit HMAC secret; each envelope targets one peer, carries a random ID, allowed category, operator_reported origin, issue time and expiry of at most 600 seconds. No commands, IPs, logs, usernames or raw data. Authentication proves shared-key possession, not asymmetric signature, OS identity or authenticity of observation. Distinct categories/peers do not prove independence. No automatic sensor or Aegis integration.

## Local demonstration
`py -3 -B core/cooperative.py demo`
First envelope accepted, repeated envelope classified duplicate; temporary SQLite memory is removed. Real memory stores only pseudonymous sender, ID, category, expiry and maximum clock; 256 active entries, rejects new reports when full, expiration and basic clock rollback protection while database integrity holds. SQLite limit 512 pages (size depends on page size); no protection against local database tampering. Metadata may remain in free pages after expiration; not secure erasure.

## Experimental exchange between two authorized computers
Use a private directory outside the repository protected by OS permissions. Windows example, ordinary terminal:
```powershell
py -3 -B core/cooperative.py pair-create device-a device-b --directory "$env:LOCALAPPDATA\UIM-pair-lab"
```
Privately distribute device-b.json to operator B, keep device-a.json with A and appropriately remove surplus copies. Both contain the same plaintext key; never send in chat, commit, or use in production. Windows permissions inherit from parent; check ACL before creation. Secret is not printed. No remote provisioning, PKI, automatic rotation or revocation; discontinue use and remove old files on both sides to revoke manually. Never reuse keys across pairs.

On A, in UIM directory, with existing private path:
```powershell
py -3 -B core/cooperative.py export --pair "$env:LOCALAPPDATA\UIM-pair-lab\device-a.json" --kind auth.failure --out "$env:LOCALAPPDATA\report-a.json"
```
Category is a manual report, not a detection. Transfer only report-a.json over an authorized protected channel. On B, put device-b.json and report-a.json in its private directory and run:
```powershell
py -3 -B core/cooperative.py import --pair "$env:LOCALAPPDATA\device-b.json" --input "$env:LOCALAPPDATA\report-a.json" --db "$env:LOCALAPPDATA\uim-memory-b.db"
py -3 -B core/cooperative.py status --local device-b --db "$env:LOCALAPPDATA\uim-memory-b.db"
```
Reports expire quickly; synchronize clocks. Repeated import does not increase counts. Memory must remain private and intact. Status only recommends local review; no rules, blocks or messages sent. Pair revocation does not retroactively remove accepted metadata; it expires.

## Roadmap
Asymmetric identity and protected provisioning, secure authenticated transport, revocation, correlation with locally verified evidence, notification storm prevention, controlled Aegis integration, adversarial tests, scoped isolation with recovery plan. No remote alert authorizes intervention.
