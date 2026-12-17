"""Bounded local read-only bridge / Ponte local limitada somente leitura."""
import argparse
import ipaddress
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uim

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 262144
MAX_ROWS = 256

def unique(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("duplicate JSON key")
        out[k] = v
    return out

def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)

def ip(value):
    if not isinstance(value, str) or len(value) > 64 or "%" in value:
        return None
    try:
        return str(ipaddress.ip_address(value))
    except ValueError:
        return None

def jsonlines(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("input limit")
    lines = raw.splitlines()
    if len(lines) > MAX_ROWS or any(len(l) > 16384 for l in lines):
        raise ValueError("record limit")
    for line in lines:
        if line.strip():
            obj = decode(line)
            if not isinstance(obj, dict):
                raise ValueError("record type")
            yield obj

class Batch:
    def __init__(self):
        self.rows = []
        self.aliases = {}
        self.gap = False
        self.last = 0
    def add(self, at, source, kind):
        if type(at) is not int or not self.last <= at < 2**64:
            raise ValueError("clock")
        if len(self.rows) >= MAX_ROWS:
            self.gap = True
            return
        if kind not in ("failure", "change", "success"):
            raise ValueError("kind")
        if kind == "failure" and source is None:
            self.gap = True
            return
        # Stable only inside this batch. Reserve alias 1 for source-free changes.
        alias = 1
        if source is not None:
            alias = self.aliases.setdefault(source, len(self.aliases) + 2)
        self.rows.append(f"{len(self.rows)+1}\t{at}\t{alias}\t{kind}\n")
        self.last = at
    def payload(self):
        return "".join(self.rows).encode("ascii")

def journal(raw):
    b = Batch()
    boot = None
    seen = set()
    last_us = 0
    count = 0
    for obj in jsonlines(raw):
        count += 1
        bid, ts, cursor = (obj.get(k) for k in ("_BOOT_ID", "__MONOTONIC_TIMESTAMP", "__CURSOR"))
        if not isinstance(bid, str) or not re.fullmatch("[0-9a-f]{32}", bid):
            raise ValueError("boot id")
        if boot is not None and boot != bid:
            raise ValueError("mixed boots")
        boot = bid
        if not isinstance(ts, str) or not re.fullmatch("[0-9]{1,20}", ts):
            raise ValueError("timestamp")
        us = int(ts)
        if not last_us <= us < 2**64:
            raise ValueError("timestamp ordering")
        last_us = us
        if not isinstance(cursor, str) or not 1 <= len(cursor) <= 512 or cursor in seen:
            raise ValueError("cursor")
        seen.add(cursor)
        parsed = uim.normalize(obj, "journal")
        if parsed is None:
            b.gap = True
        elif parsed[0] == "auth.failure":
            b.add(us // 1000000, parsed[1], "failure")
    return b, {"input_records": count, "source": "journal_export", "coverage": "partial" if count else "unknown"}

def windows():
    import windows_native as native
    if os.name != "nt" or native.elevated():
        raise ValueError("ordinary Windows session required")
    b = Batch()
    sensor = native.Sensor(native.EventLog())
    states = {"Security": "unknown", "System": "unknown"}
    start = time.monotonic()
    count = 0
    for i in range(4):
        if i:
            time.sleep(2)
        events = sensor.poll()
        if len(events) >= native.LIMIT:
            b.gap = True
        for event in events:
            kind = event.get("type")
            at = int(time.monotonic() - start)
            if kind == "sensor.status":
                ch, status = event.get("channel"), event.get("status")
                if ch in states:
                    states[ch] = status
                if status in ("gap", "unavailable", "recovered"):
                    b.gap = True
            elif kind == "auth.failure":
                count += 1
                b.add(at, ip(event.get("source")), "failure")
            elif kind in ("audit.clear", "service.change", "firewall.change"):
                count += 1
                b.add(at, None, "change")
    return b, {"input_records": count, "source": "windows_event_log", "channels": states,
               "coverage": "partial" if any(v in ("ready", "recovered") for v in states.values()) else "unknown"}

def external(raw, mode):
    if len(raw) > MAX_BYTES:
        raise ValueError("input limit")
    if mode == "wazuh":
        records = list(jsonlines(raw))
    elif mode == "crowdsec":
        records = decode(raw)
        if not isinstance(records, list) or len(records) > MAX_ROWS or not all(isinstance(r, dict) for r in records):
            raise ValueError("alert list")
    else:
        raise ValueError("source")
    accepted = 0
    aliases = set()
    seen = set()
    for r in records:
        if mode == "wazuh":
            rule, data = r.get("rule"), r.get("data")
            if not isinstance(rule, dict) or not isinstance(data, dict):
                continue
            groups = rule.get("groups")
            if not isinstance(groups, list) or not any(g in ("authentication_failed", "authentication_failures") for g in groups):
                continue
            address = ip(data.get("srcip"))
        else:
            src = r.get("source")
            if not isinstance(src, dict) or src.get("scope") != "Ip" or r.get("scenario") not in ("crowdsecurity/ssh-bf", "crowdsecurity/ssh-bf_user-enum"):
                continue
            address = ip(src.get("ip") or src.get("value"))
        identifier = r.get("id")
        if type(identifier) is int and identifier >= 0:
            identifier = str(identifier)
        if not isinstance(identifier, str) or not 1 <= len(identifier) <= 128 or identifier in seen or address is None:
            continue
        seen.add(identifier)
        aliases.add(address)
        accepted += 1
    # Imported alerts are not local events; never expand events_count or execute decisions.
    return {"schema": "uim.interop.external.v1", "source": mode, "input_records": len(records),
            "matched_alerts": accepted, "distinct_reported_sources": len(aliases),
            "provenance_verified": False, "local_events": 0, "review_only": True,
            "action": "none", "applied": False}

def aggregate(b, meta):
    result = None
    if b.rows:
        exe = ROOT / "rust" / "target" / "release" / ("uim-native.exe" if os.name == "nt" else "uim-native")
        # Fixed local executable; no shell, no untrusted command arguments.
        version = subprocess.run([str(exe), "--version"], capture_output=True, timeout=5, check=True)
        if version.stdout.strip() != uim.VERSION.encode("ascii"):
            raise ValueError("binary version mismatch")
        child = subprocess.run([str(exe), "--evidence-replay"], input=b.payload(), capture_output=True, timeout=10, check=True)
        if len(child.stdout) > 16384:
            raise ValueError("output limit")
        result = decode(child.stdout)
        if not isinstance(result, dict) or result.get("schema") != "uim.evidence.aggregate.v1" or result.get("applied") is not False or result.get("action") != "none" or result.get("records") != len(b.rows):
            raise ValueError("unexpected result")
    return {"schema": "uim.interop.local.v1", **meta, "normalized_records": len(b.rows),
            "input_gap": b.gap, "rust_aggregate": result, "provenance_verified": False,
            "action": "none", "applied": False}

def main():
    p = argparse.ArgumentParser(description="Read-only event bridge / Ponte de eventos somente leitura")
    p.add_argument("mode", choices=("windows", "journal", "wazuh", "crowdsec", "demo"))
    a = p.parse_args()
    try:
        if a.mode == "windows":
            b, meta = windows()
            result = aggregate(b, meta)
        elif a.mode == "demo":
            b = Batch()
            for i in range(5):
                b.add(i, "192.0.2.1", "failure")
            b.add(5, None, "change")
            result = aggregate(b, {"source": "synthetic", "coverage": "lab", "input_records": 6})
        else:
            raw = sys.stdin.buffer.read(MAX_BYTES+1)
            if a.mode == "journal":
                b, meta = journal(raw)
                result = aggregate(b, meta)
            else:
                result = external(raw, a.mode)
        print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
        return 0
    except (OSError, ValueError, TypeError, RecursionError, subprocess.SubprocessError):
        print("Bridge unavailable or invalid input / Ponte indisponivel ou entrada invalida", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
