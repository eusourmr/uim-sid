#!/usr/bin/env python3
"""UIM/SID 0.7.7: observation only / somente observação."""
import argparse
import collections
import hashlib
import hmac
import ipaddress
import json
import re
import secrets
import sys
import time
from pathlib import Path

VERSION = "0.7.7"
MAX_LINE = 16384
MAX_SOURCES = 1024
WINDOW = 60
THRESHOLD = 5
TEXT = {
    "observe": ("Authentication failure observed.", "Falha de autenticação observada."),
    "alert": ("Repeated authentication failures; review required.", "Falhas repetidas de autenticação; revisão necessária."),
    "uncertain": ("Unrecognized or invalid event; no conclusion.", "Evento desconhecido ou inválido; sem conclusão."),
    "ignored": ("Event outside current scope.", "Evento fora do escopo atual."),
    "change": ("System configuration change reported; review required.", "Alteração de configuração informada; revisão necessária."),
    "coverage": ("Sensor coverage changed; review required.", "Cobertura do sensor alterada; revisão necessária."),
    "health": ("Sensor heartbeat; not proof of protection.", "Sinal de atividade do sensor; não comprova proteção."),
    "capacity": ("Source capacity reached; oldest state evicted.", "Limite de origens atingido; estado mais antigo removido."),
}
# Only explicit SSH failure messages / Apenas mensagens explícitas de falha SSH.
SSH_FAILURE = re.compile(r"^Failed (?:password|publickey|keyboard-interactive(?:/pam)?) for (?:invalid user )?.{1,256}? from ([0-9A-Fa-f:.]{1,64}) port [0-9]{1,5}(?: |$)")

def normalize(value, mode):
    if not isinstance(value, dict):
        return None
    if mode == "journal":
        if value.get("_COMM") not in ("sshd", "sshd-session"):
            return ("ignored", None)
        msg = value.get("MESSAGE")
        if not isinstance(msg, str):
            return None
        match = SSH_FAILURE.match(msg)
        if not match:
            return ("ignored", None)
        raw = match.group(1)
    else:
        if value.get("schema") != "uim.event.v1":
            return None
        if value.get("type") != "auth.failure":
            return None
        raw = value.get("source")
    if not isinstance(raw, str) or len(raw) > 64 or "%" in raw:
        return None
    try:
        return ("auth.failure", str(ipaddress.ip_address(raw)))
    except ValueError:
        return None

class Core:
    def __init__(self, clock=time.monotonic, key=None, threshold=THRESHOLD,
                 window=WINDOW, max_sources=MAX_SOURCES):
        if not all(type(v) is int for v in (threshold, window, max_sources)) or not (2 <= threshold <= 20 and 10 <= window <= 300 and 16 <= max_sources <= 4096):
            # Small test cores may use lower capacity / Testes podem usar capacidade menor.
            if not (type(max_sources) is int and 1 <= max_sources < 16 and type(threshold) is int and 2 <= threshold <= 20 and type(window) is int and 10 <= window <= 300):
                raise ValueError("invalid core limits / limites inválidos")
        self.clock = clock
        self.key = secrets.token_bytes(32) if key is None else key
        self.threshold = threshold
        self.window = window
        self.max_sources = max_sources
        self.states = collections.OrderedDict()

    def result(self, code, **fields):
        en, pt = TEXT[code]
        return {"schema": "uim.decision.v1", "version": VERSION,
                "mode": "observe", "action": "none", "code": code,
                "message": {"en": en, "pt-BR": pt}, **fields}

    def evaluate(self, event, mode="event"):
        if mode == "event" and isinstance(event, dict) and event.get("schema") == "uim.event.v1":
            kind = event.get("type")
            event_id = event.get("event_id")
            mapping = {"service.change": (7040, 7045), "firewall.change": (4946, 4947, 4948), "audit.clear": (1102,)}
            if isinstance(kind, str) and kind in mapping:
                if type(event_id) is not int or event_id not in mapping[kind]:
                    return self.result("uncertain")
                return self.result("change", event_type=kind, event_id=event_id,
                                   evidence="input_reported", recommendation="review")
            if kind == "sensor.status":
                channel = event.get("channel")
                status = event.get("status")
                if channel not in ("Security", "System") or status not in ("ready", "unavailable", "gap", "recovered"):
                    return self.result("uncertain")
                error = event.get("error_code")
                return self.result("coverage", channel=channel, status=status, evidence="input_reported",
                                   error_code=error if type(error) is int and 0 <= error <= 4294967295 else None)
            if kind == "sensor.heartbeat":
                return self.result("health", evidence="input_reported")
            if kind == "auth.failure" and event.get("source") in (None, "", "-"):
                return self.result("uncertain", event_type="auth.failure", evidence="input_reported")
        normalized = normalize(event, mode)
        if normalized is None:
            return self.result("uncertain")
        kind, source = normalized
        if kind == "ignored":
            return self.result("ignored")
        now = self.clock()
        # Arrival time only; bounded state / Apenas tempo de chegada; estado limitado.
        while self.states:
            oldest = next(iter(self.states))
            if self.states[oldest][-1] > now - self.window:
                break
            self.states.popitem(last=False)
        times = self.states.pop(source, None)
        evicted = False
        if times is None:
            if len(self.states) >= self.max_sources:
                self.states.popitem(last=False)
                evicted = True
            times = collections.deque(maxlen=self.threshold)
        while times and times[0] <= now - self.window:
            times.popleft()
        times.append(now)
        self.states[source] = times
        alias = hmac.new(self.key, source.encode("ascii"), hashlib.sha256).hexdigest()[:24]
        return self.result("alert" if len(times) >= self.threshold else "observe",
                           source_alias=alias, count=len(times), window_seconds=self.window,
                           capacity_eviction=evicted, evidence="input_reported")

def records(stream):
    # Bound a record before decoding / Limitar registro antes da decodificação.
    while True:
        data = stream.readline(MAX_LINE + 1)
        if not data:
            return
        if len(data) > MAX_LINE:
            while data and not data.endswith(b"\n"):
                data = stream.readline(MAX_LINE + 1)
            yield None
            continue
        try:
            yield json.loads(data.decode("utf-8"))
        except (ValueError, UnicodeError, RecursionError):
            yield None

def load_policy(path):
    """Explicit bounded policy / Política explícita e limitada."""
    if path is None:
        return dict(threshold=THRESHOLD, window=WINDOW, max_sources=MAX_SOURCES)
    with Path(path).open("rb") as f:
        raw = f.read(4097)
    if len(raw) > 4096:
        raise ValueError("policy too large / política muito grande")
    data = json.loads(raw.decode("utf-8"))
    keys = {"schema", "threshold", "window", "max_sources"}
    if not isinstance(data, dict) or set(data) != keys or data["schema"] != "uim.policy.v1":
        raise ValueError("invalid policy schema / esquema inválido")
    values = {k: data[k] for k in keys - {"schema"}}
    if any(type(v) is not int for v in values.values()) or not (2 <= values["threshold"] <= 20 and 10 <= values["window"] <= 300 and 16 <= values["max_sources"] <= 4096):
        raise ValueError("invalid policy limits / limites inválidos")
    return values

def simulate(result):
    """Never enforce / Nunca executar contenção."""
    return dict(result, simulation={"enabled": True, "applied": False,
                "proposed": "review_temporary_restriction" if result["code"] == "alert" else "none"})

def main():
    parser = argparse.ArgumentParser(description="UIM/SID observer / observador")
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--input", choices=("event", "journal"), default="event",
                        help="Normalized JSONL or Linux journal JSON / JSONL normalizado ou journal Linux")
    parser.add_argument("--alerts-only", action="store_true",
                        help="Emit alerts, uncertainty and capacity warnings only / Somente alertas, incerteza e avisos de capacidade")
    parser.add_argument("--policy", help="Local policy JSON / Política local JSON")
    parser.add_argument("--simulate", action="store_true", help="Propose only; no enforcement / Apenas propor; sem executar")
    args = parser.parse_args()
    try:
        core = Core(**load_policy(args.policy))
    except (OSError, ValueError, RecursionError):
        print("Invalid or unreadable policy / Política inválida ou ilegível", file=sys.stderr)
        return 2
    try:
        for record in records(sys.stdin.buffer):
            result = core.evaluate(record, args.input)
            if args.simulate:
                result = simulate(result)
            if not args.alerts_only or result["code"] in ("alert", "uncertain", "change", "coverage", "health") or result.get("capacity_eviction"):
                print(json.dumps(result, ensure_ascii=True), flush=True)
    except (KeyboardInterrupt, BrokenPipeError):
        return 0
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
