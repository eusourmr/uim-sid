"""Bounded conservative local correlation / Correlacao local conservadora.
All inputs remain reported signals, not independently verified facts.
No enforcement, no remote commands, no external notifications.
"""
import math
import time
import emergency

LOCAL_KINDS={"auth.failure":"identity","service.change":"endpoint",
             "firewall.change":"network","audit.clear":"integrity","tcp.deviation":"network"}
PEER_KINDS={"auth.failure","service.change","firewall.change","audit.clear","coverage.gap"}
READY={"ready","recovered"}

class Correlator:
    def __init__(self,clock=time.monotonic,window=120):
        if type(window) is not int or not 10<=window<=600:
            raise ValueError("invalid window / janela invalida")
        self.clock=clock
        self.window=window
        self.last_time=None
        self.recent={}
        self.channels={"Security":"unknown","System":"unknown"}
        self.network_available=False
        self.network_streak=0
        self.network_profile=None
        self.last_signature=None
        self.changes=0

    def _now(self):
        now=self.clock()
        if not isinstance(now,(int,float)) or not math.isfinite(now) or (self.last_time is not None and now<self.last_time):
            raise ValueError("invalid monotonic clock / relogio monotono invalido")
        self.last_time=now
        self.recent={k:v for k,v in self.recent.items() if v>now-self.window}
        return now

    def decision(self,result):
        now=self._now()
        if not isinstance(result,dict) or result.get("schema")!="uim.decision.v1":
            raise ValueError("invalid decision / decisao invalida")
        code=result.get("code")
        if code=="coverage":
            channel,status=result.get("channel"),result.get("status")
            if channel not in self.channels or status not in ("ready","recovered","gap","unavailable"):
                raise ValueError("invalid coverage / cobertura invalida")
            self.channels[channel]=status
        elif code=="alert":
            self.recent["auth.failure"]=now
        elif code=="change" and result.get("event_type") in ("service.change","firewall.change","audit.clear"):
            self.recent[result["event_type"]]=now

    def network(self,profile,baseline):
        now=self._now()
        if profile is None:
            self.network_available=False
            self.network_streak=0
            self.network_profile=None
            return
        if not isinstance(profile,dict) or set(profile)!={"established_tcp","process_count","largest_process_connections"}:
            raise ValueError("invalid profile / perfil invalido")
        total,n,largest=(profile[k] for k in ("established_tcp","process_count","largest_process_connections"))
        if any(type(v) is not int or not 0<=v<=1000000 for v in (total,n,largest)) or n>total or largest>total or (total==0 and (n or largest)) or (total>0 and (not n or not largest or largest+n-1>total)):
            raise ValueError("invalid counts / contagens invalidas")
        self.network_available=True
        self.network_profile=dict(profile)
        deviation=baseline.get("deviation")
        # Two consecutive out-of-range samples are context, not proof.
        if deviation in ("above_range","below_range") and baseline.get("warmup") is False:
            self.network_streak=min(2,self.network_streak+1)
            if self.network_streak==2:
                self.recent["tcp.deviation"]=now
        else:
            self.network_streak=0

    def snapshot(self,peer_status=None,critical=True):
        self._now()
        if type(critical) is not bool:
            raise ValueError("invalid asset policy / politica invalida")
        peer_state="not_configured" if peer_status is None else "available"
        peer_kinds=set()
        peer_trust_model="none"
        if peer_status is not None:
            if not isinstance(peer_status,dict):
                raise ValueError("invalid peer status / estado invalido")
            if peer_status.get("schema")=="uim.cooperative.unavailable.v1":
                peer_state="unavailable"
            else:
                model=peer_status.get("trust_model","hmac_legacy_or_unspecified")
                if model not in ("ed25519_explicit_pinning","hmac_legacy_or_unspecified"):
                    raise ValueError("unknown trust model / modelo de confianca desconhecido")
                peer_trust_model=model
                categories=peer_status.get("categories")
                if peer_status.get("schema")!="uim.cooperative.status.v1" or not isinstance(categories,list) or len(categories)>len(PEER_KINDS):
                    raise ValueError("invalid peer status / estado invalido")
                for row in categories:
                    if not isinstance(row,dict) or row.get("kind") not in PEER_KINDS or type(row.get("reports")) is not int or not 1<=row["reports"]<=256:
                        raise ValueError("invalid peer category / categoria invalida")
                    peer_kinds.add(row["kind"])
        local=sorted(self.recent)
        overlap=sorted(set(local)&peer_kinds)
        coverage=all(v in READY for v in self.channels.values()) and self.network_available
        signals=[{"kind":k,"verified":False,"severe":False} for k in sorted({LOCAL_KINDS[k] for k in local}|{LOCAL_KINDS[k] for k in peer_kinds if k in LOCAL_KINDS})]
        if "coverage.gap" in peer_kinds:
            signals.append({"kind":"integrity","verified":False,"severe":False})
        aegis=emergency.evaluate(signals,critical=critical,coverage=coverage and peer_state!="unavailable")
        signature=(aegis["level"],tuple(local),tuple(sorted(peer_kinds)),tuple(sorted(self.channels.items())),self.network_available,peer_state,peer_trust_model)
        changed=signature!=self.last_signature
        if changed:
            self.changes+=1
            self.last_signature=signature
        return {"schema":"uim.correlation.v1","window_seconds":self.window,"channels":dict(self.channels),
                "coverage":coverage,"network_available":self.network_available,"network":self.network_profile,
                "local_reported_signals":local,"peer_reported_categories":sorted(peer_kinds),"peer_state":peer_state,"peer_trust_model":peer_trust_model,
                "category_overlap":overlap,"independent_corroboration_verified":False,
                "critical_asset_assumed":critical,"aegis":aegis,"state_changed":changed,"state_changes":self.changes,
                "action":"none","applied":False,"notification":"local_report_only"}

def demo():
    from uim import Core
    clock=lambda:100
    c=Correlator(clock)
    core=Core(clock=clock)
    for channel in ("Security","System"):
        c.decision(core.evaluate({"schema":"uim.event.v1","type":"sensor.status","channel":channel,"status":"ready"}))
    c.network({"established_tcp":8,"process_count":3,"largest_process_connections":4},{"deviation":"warming_up","warmup":True})
    c.decision(core.evaluate({"schema":"uim.event.v1","type":"audit.clear","event_id":1102}))
    return c.snapshot({"schema":"uim.cooperative.status.v1","categories":[{"kind":"audit.clear","reports":1}]})
