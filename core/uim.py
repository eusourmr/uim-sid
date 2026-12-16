#!/usr/bin/env python3
"""UIM/SID 0.2.0: observation only / somente observação."""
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

VERSION = "0.2.0"
MAX_LINE = 16384
MAX_SOURCES = 1024
WINDOW = 60
THRESHOLD = 5
TEXT = {
    "observe": ("Authentication failure observed.", "Falha de autenticação observada."),
    "alert": ("Repeated authentication failures; review required.", "Falhas repetidas de autenticação; revisão necessária."),
    "uncertain": ("Unrecognized or invalid event; no conclusion.", "Evento desconhecido ou inválido; sem conclusão."),
    "ignored": ("Event outside current scope.", "Evento fora do escopo atual."),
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

def main():
    parser = argparse.ArgumentParser(description="UIM/SID observer / observador")
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--input", choices=("event", "journal"), default="event",
                        help="Normalized JSONL or Linux journal JSON / JSONL normalizado ou journal Linux")
    parser.add_argument("--alerts-only", action="store_true",
                        help="Emit alerts, uncertainty and capacity warnings only / Somente alertas, incerteza e avisos de capacidade")
    args = parser.parse_args()
    core = Core()
    try:
        for record in records(sys.stdin.buffer):
            result = core.evaluate(record, args.input)
            if not args.alerts_only or result["code"] in ("alert", "uncertain") or result.get("capacity_eviction"):
                print(json.dumps(result, ensure_ascii=True), flush=True)
    except (KeyboardInterrupt, BrokenPipeError):
        return 0
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
