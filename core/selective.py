"""Real application-level selective defense in a self-owned loopback lab.
Defesa seletiva real na camada de aplicacao em laboratorio loopback proprio.
Never modifies OS firewall, routes, processes or external services.
"""
import argparse
from collections import deque
import hmac
import json
import math
import secrets
import socket
import time

TARGET="lab.workload"
ESSENTIAL="lab.essential"
MAX_TTL=30
APPROVAL_TTL=10
AUDIT_LIMIT=64
TIMEOUT=1

class Gate:
    """Single-owner, single-thread policy and lease state."""
    def __init__(self,clock=time.monotonic):
        self.clock=clock
        self.last=None
        self.pending=None
        self.deadline=None
        self.audit=deque(maxlen=AUDIT_LIMIT)
        self.sequence=0
        self.clock_fault=False

    def record(self,event):
        self.sequence+=1
        self.audit.append({"sequence":self.sequence,"event":event,"scope":TARGET})

    def now(self):
        n=self.clock()
        if type(n) not in (int,float) or not math.isfinite(n) or (self.last is not None and n<self.last):
            self.deadline=None
            self.pending=None
            if not self.clock_fault:self.record("clock_fault_released")
            self.clock_fault=True
            raise ValueError("invalid clock / relogio invalido")
        self.last=n
        if self.clock_fault:
            raise ValueError("new lab required / novo laboratorio exigido")
        if self.deadline is not None and n>=self.deadline:
            self.deadline=None
            self.record("expired")
        if self.pending is not None and n>=self.pending[2]:
            self.pending=None
            self.record("approval_expired")
        return n

    def propose(self,target,ttl):
        now=self.now()
        if target!=TARGET or type(ttl) is not int or not 1<=ttl<=MAX_TTL:
            raise ValueError("lab workload only / somente carga de laboratorio")
        if self.deadline is not None or self.pending is not None:
            raise ValueError("existing lease or approval / restricao ou autorizacao existente")
        token=secrets.token_hex(16)
        self.pending=(token,ttl,now+APPROVAL_TTL)
        self.record("proposed")
        return token

    def approve(self,token,confirmed=False):
        now=self.now()
        if confirmed is not True or not isinstance(token,str) or len(token)!=32 or not token.isascii() or self.pending is None or not hmac.compare_digest(token,self.pending[0]):
            raise ValueError("explicit approval required / autorizacao explicita exigida")
        ttl=self.pending[1]
        self.pending=None
        self.deadline=now+ttl
        self.record("activated")

    def rollback(self):
        had=self.deadline is not None or self.pending is not None
        self.deadline=None
        self.pending=None
        if had:self.record("rolled_back")

    def dispatch(self,lane):
        if lane not in (TARGET,ESSENTIAL):
            return "invalid"
        try:
            self.now()
        except ValueError:
            # Availability-first in this lab; no restriction survives a clock fault.
            return "allow"
        if lane==TARGET and self.deadline is not None:
            return "deny"
        return "allow"

    def status(self):
        try:self.now()
        except ValueError:pass
        return {"schema":"uim.selective.lab.v1","scope":TARGET,
                "active":self.deadline is not None,"pending":self.pending is not None,
                "clock_fault":self.clock_fault,"essential_restricted":False,
                "os_enforcement":False,"audit":list(self.audit)}

class Gateway:
    """Private test harness, not a daemon. Only fixed one-byte application probes.
    TCP is real; no OS-level blocking is performed.
    """
    def __init__(self,gate):
        self.gate=gate
        self.listener=None
    def __enter__(self):
        s=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        try:
            if hasattr(socket,"SO_EXCLUSIVEADDRUSE"):
                s.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
            s.bind(("127.0.0.1",0))
            s.listen(1)
            s.settimeout(TIMEOUT)
            self.listener=s
            return self
        except BaseException:
            s.close()
            raise
    def __exit__(self,*exc):
        self.gate.rollback()
        if self.listener is not None:
            self.listener.close()
            self.listener=None
    def probe(self,lane):
        if self.listener is None or lane not in (TARGET,ESSENTIAL):
            raise ValueError("invalid lab probe / sonda invalida")
        request=b"W" if lane==TARGET else b"E"
        with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as client:
            client.settimeout(TIMEOUT)
            client.connect(self.listener.getsockname())
            client.sendall(request)
            client.shutdown(socket.SHUT_WR)
            conn,peer=self.listener.accept()
            with conn:
                conn.settimeout(TIMEOUT)
                if peer!=client.getsockname():
                    raise ValueError("unexpected local connection / conexao local inesperada")
                raw=conn.recv(1)
                if conn.recv(1)!=b"" or raw not in (b"W",b"E"):
                    raise ValueError("invalid request / solicitacao invalida")
                actual=TARGET if raw==b"W" else ESSENTIAL
                response=self.gate.dispatch(actual)
                conn.sendall(b"A" if response=="allow" else b"D")
            reply=client.recv(1)
            if reply not in (b"A",b"D") or client.recv(1)!=b"":
                raise ValueError("invalid response / resposta invalida")
            return "allow" if reply==b"A" else "deny"

def demo():
    # Clock is controlled solely to demonstrate expiry without waiting.
    tick=[100]
    gate=Gate(lambda:tick[0])
    with Gateway(gate) as service:
        before=service.probe(TARGET)
        gate.approve(gate.propose(TARGET,5),confirmed=True)
        restricted=service.probe(TARGET)
        essential=service.probe(ESSENTIAL)
        gate.rollback()
        restored=service.probe(TARGET)
        gate.approve(gate.propose(TARGET,5),confirmed=True)
        tick[0]+=5
        expired=service.probe(TARGET)
        state=gate.status()
    result={"before":before,"restricted":restricted,"essential":essential,
            "after_rollback":restored,"after_expiry":expired,
            "real_loopback_tcp":True,"synthetic_workload":True,
            "expiry_clock_simulated":True,"os_enforcement":False,
            "active_after":gate.status()["active"],"audit":state["audit"]}
    if (before,restricted,essential,restored,expired)!=("allow","deny","allow","allow","allow") or result["active_after"]:
        raise ValueError("lab qualification failed / homologacao do laboratorio falhou")
    return result

def main():
    p=argparse.ArgumentParser(description="Self-owned loopback lab / Laboratorio loopback proprio")
    p.add_argument("--demo",action="store_true",required=True)
    p.parse_args()
    try:
        print(json.dumps(demo(),ensure_ascii=True))
        return 0
    except (OSError,ValueError):
        print("Lab failed; no OS rules changed / Laboratorio falhou; nenhuma regra do SO alterada")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
