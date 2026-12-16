"""Opt-in bounded operational history / Historico operacional limitado voluntario.
Only aggregate metadata. No proof of incident, no protection claim.
"""
import json
import math
import os
from pathlib import Path
import secrets
import sqlite3
import tempfile
import time

RETENTION=7*86400
MAX_EVENTS=512
MAX_SESSIONS=16
STALE=90
MAX_PAYLOAD=2048
CHANNELS=("ready","recovered","gap","unavailable","unknown")
SIGNALS=("auth.failure","service.change","firewall.change","audit.clear","tcp.deviation","coverage.gap")
MODES=("observer","broker")
ENDS=("ended","interrupted","failed")

def default_path():
    root=Path(os.environ.get("LOCALAPPDATA",str(Path.home()))) if os.name=="nt" else Path.home()
    return root/("UIM-SID" if os.name=="nt" else ".uim-sid")/"history.db"

def clock(now=None):
    now=int(time.time()) if now is None else now
    if type(now) is not int or not 0<=now<=2**40:
        raise ValueError("invalid clock / relogio invalido")
    return now

def count(v,limit=1000000):
    if type(v) is not int or not 0<=v<=limit:
        raise ValueError("invalid count / contagem invalida")
    return v

def enum(v,allowed):
    if v not in allowed:
        raise ValueError("invalid enum / valor invalido")
    return v

def signals(values):
    if not isinstance(values,list) or len(values)>len(SIGNALS):
        raise ValueError("invalid signals / sinais invalidos")
    return sorted(set(enum(v,SIGNALS) for v in values))

def sanitize(state,working_set=None,cpu_percent=None):
    if not isinstance(state,dict) or state.get("schema")!="uim.correlation.v1" or state.get("action")!="none" or state.get("applied") is not False:
        raise ValueError("invalid correlation / correlacao invalida")
    coverage=state["coverage"]
    if type(coverage) is not bool:
        raise ValueError("invalid coverage / cobertura invalida")
    aegis=state["aegis"]
    if aegis.get("action")!="none" or aegis.get("applied") is not False:
        raise ValueError("enforcement outside scope / intervencao fora do escopo")
    profile=state["network"]
    network=None if profile is None else {k:count(profile[k]) for k in ("established_tcp","process_count","largest_process_connections")}
    if coverage and (network is None or any(state["channels"][k] not in ("ready","recovered") for k in ("Security","System"))):
        raise ValueError("inconsistent coverage / cobertura inconsistente")
    if working_set is not None:
        count(working_set,2**50)
    if cpu_percent is not None and (type(cpu_percent) not in (int,float) or not math.isfinite(cpu_percent) or not 0<=cpu_percent<=100000):
        raise ValueError("invalid cpu / CPU invalida")
    if aegis["level"]=="normal" and (not coverage or state["local_reported_signals"] or state["peer_reported_categories"] or state["peer_state"]=="unavailable"):
        raise ValueError("inconsistent normal state / estado normal inconsistente")
    return {"level":enum(aegis["level"],("normal","investigate")),
            "coverage":coverage,"channels":{k:enum(state["channels"][k],CHANNELS) for k in ("Security","System")},
            "network":network,"local_signals":signals(state["local_reported_signals"]),
            "peer_signals":signals(state["peer_reported_categories"]),
            "peer_state":enum(state["peer_state"],("not_configured","available","unavailable")),
            "peer_trust":enum(state.get("peer_trust_model","none"),("none","hmac_legacy_or_unspecified","ed25519_explicit_pinning")),
            "working_set_bytes":working_set,"average_one_core_cpu_percent":cpu_percent,
            "action":"none","applied":False,"independent_corroboration_verified":False}

def encoded(obj):
    raw=json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False)
    if len(raw)>MAX_PAYLOAD:
        raise ValueError("history limit / limite de historico")
    return raw

def signature(snapshot):
    return encoded({k:snapshot[k] for k in ("level","coverage","channels","local_signals","peer_signals","peer_state","peer_trust")})

class Journal:
    def __init__(self,path,mode,now=None):
        now=clock(now)
        self.mode=enum(mode,MODES)
        self.id=secrets.token_hex(16)
        self.previous=None
        self.path=Path(path)
        self.path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        self.db=sqlite3.connect(str(self.path),timeout=0.25)
        try:
            self.db.execute("PRAGMA trusted_schema=OFF")
            self.db.execute("PRAGMA journal_mode=DELETE")
            self.db.execute("PRAGMA max_page_count=1024")
            self.db.execute("CREATE TABLE IF NOT EXISTS uim_history_sessions (sid TEXT PRIMARY KEY, mode TEXT NOT NULL, started INTEGER NOT NULL, updated INTEGER NOT NULL, lifecycle TEXT NOT NULL, snapshot TEXT)")
            self.db.execute("CREATE TABLE IF NOT EXISTS uim_history_events (seq INTEGER PRIMARY KEY, sid TEXT NOT NULL, ts INTEGER NOT NULL, kind TEXT NOT NULL, snapshot TEXT)")
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                self._prune(now)
                n=self.db.execute("SELECT count(*) FROM uim_history_sessions").fetchone()[0]
                if n>=MAX_SESSIONS:
                    # Never evict a recently reporting session / Nao remove sessao recente.
                    row=self.db.execute("SELECT sid FROM uim_history_sessions WHERE lifecycle!='reporting' OR updated<? ORDER BY updated LIMIT 1",(now-STALE,)).fetchone()
                    if row is None:
                        raise ValueError("session capacity / capacidade de sessoes")
                    self.db.execute("DELETE FROM uim_history_sessions WHERE sid=?",row)
                self.db.execute("INSERT INTO uim_history_sessions VALUES(?,?,?,?,?,NULL)",(self.id,self.mode,now,now,"reporting"))
                self._event(now,"started",None)
        except BaseException:
            self.db.close()
            raise

    def _prune(self,now):
        self.db.execute("DELETE FROM uim_history_events WHERE ts<?",(now-RETENTION,))
        self.db.execute("DELETE FROM uim_history_sessions WHERE updated<?",(now-RETENTION,))

    def _event(self,now,kind,raw):
        self.db.execute("INSERT INTO uim_history_events(sid,ts,kind,snapshot) VALUES(?,?,?,?)",(self.id,now,kind,raw))
        self.db.execute("DELETE FROM uim_history_events WHERE seq NOT IN (SELECT seq FROM uim_history_events ORDER BY seq DESC LIMIT ?)",(MAX_EVENTS,))

    def record(self,state,working_set=None,cpu_percent=None,now=None):
        now=clock(now)
        snap=sanitize(state,working_set,cpu_percent)
        raw=encoded(snap)
        sig=signature(snap)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self._prune(now)
            if not self.db.execute("UPDATE uim_history_sessions SET updated=?,snapshot=? WHERE sid=? AND lifecycle='reporting' AND updated<=?",(now,raw,self.id,now)).rowcount:
                raise ValueError("session closed or clock rollback / sessao encerrada ou relogio retrocedeu")
            if sig!=self.previous:
                self._event(now,"state_change",raw)
        self.previous=sig

    def finish(self,reason="ended",now=None):
        now=clock(now)
        enum(reason,ENDS)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self.db.execute("UPDATE uim_history_sessions SET updated=?,lifecycle=? WHERE sid=? AND lifecycle='reporting' AND updated<=?",(now,reason,self.id,now)).rowcount:
                self._event(now,reason,None)
            self._prune(now)

    def close(self):
        self.db.close()

class Recorder:
    """History errors degrade history only, never authorize action."""
    def __init__(self,path,mode,warning):
        self.journal=None
        self.warning=warning
        if path is not None:
            try:
                self.journal=Journal(path,mode)
            except (OSError,ValueError,sqlite3.Error):
                warning()
    def record(self,state,working_set=None,cpu_percent=None):
        if self.journal is not None:
            try:
                self.journal.record(state,working_set,cpu_percent)
            except (OSError,ValueError,TypeError,KeyError,sqlite3.Error):
                self.journal.close()
                self.journal=None
                self.warning()
    def finish(self,reason):
        if self.journal is not None:
            try:
                self.journal.finish(reason)
            except (OSError,ValueError,sqlite3.Error):
                self.warning()
            finally:
                self.journal.close()
                self.journal=None

def decode(raw):
    if raw is None:
        return None
    if not isinstance(raw,str) or len(raw)>MAX_PAYLOAD:
        raise ValueError("history payload limit / limite de historico")
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result:
                raise ValueError("duplicate history field / campo duplicado")
            result[k]=v
        return result
    obj=json.loads(raw,object_pairs_hook=unique)
    # Reader rebuilds only whitelisted fields; stored database is not trusted evidence.
    if not isinstance(obj,dict):
        raise ValueError("invalid history / historico invalido")
    state={"schema":"uim.correlation.v1","action":obj["action"],"applied":obj["applied"],
           "coverage":obj["coverage"],"channels":obj["channels"],"network":obj["network"],
           "local_reported_signals":obj["local_signals"],"peer_reported_categories":obj["peer_signals"],
           "peer_state":obj["peer_state"],"peer_trust_model":obj["peer_trust"],
           "aegis":{"level":obj["level"],"action":"none","applied":False}}
    return sanitize(state,obj["working_set_bytes"],obj["average_one_core_cpu_percent"])

def read(path,now=None):
    now=clock(now)
    path=Path(path).resolve()
    empty={"schema":"uim.history.v1","sessions":[],"events":[],"storage":"absent","action":"none"}
    if not path.is_file():
        return empty
    db=sqlite3.connect(path.as_uri()+"?mode=ro",uri=True,timeout=0.25)
    try:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        sessions=[]
        for sid,mode,started,updated,lifecycle,raw in db.execute("SELECT sid,mode,started,updated,lifecycle,substr(snapshot,1,2049) FROM uim_history_sessions WHERE updated>=? ORDER BY updated DESC LIMIT ?",(now-RETENTION,MAX_SESSIONS)):
            mode=enum(mode,MODES);clock(started);clock(updated)
            enum(lifecycle,("reporting",)+ENDS)
            snap=decode(raw)
            fresh=lifecycle=="reporting" and 0<=now-updated<=STALE and snap is not None
            sessions.append({"mode":mode,"started":started,"updated":updated,"lifecycle":lifecycle,"fresh_report":fresh,"snapshot":snap})
        events=[]
        for ts,kind,raw in db.execute("SELECT ts,kind,substr(snapshot,1,2049) FROM uim_history_events WHERE ts>=? AND ts<=? ORDER BY seq DESC LIMIT ?",(now-RETENTION,now,MAX_EVENTS)):
            clock(ts)
            events.append({"ts":ts,"kind":enum(kind,("started","state_change")+ENDS),"snapshot":decode(raw)})
        return dict(empty,sessions=sessions,events=events,storage="available")
    finally:
        db.close()

def demo():
    import correlation
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"history.db"
        j=Journal(path,"observer",100)
        try:
            state=correlation.demo()
            j.record(state,1024,0.1,101)
            j.record(state,1024,0.1,102)
            active=read(path,102)
            j.finish("ended",103)
            closed=read(path,103)
            return {"state_changes":sum(e["kind"]=="state_change" for e in closed["events"]),
                    "fresh_before":active["sessions"][0]["fresh_report"],
                    "fresh_after":closed["sessions"][0]["fresh_report"],"synthetic":True,"action":"none"}
        finally:
            j.close()
