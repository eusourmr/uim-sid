"""UIM/SID cooperative evidence exchange, offline and opt-in.
Troca cooperativa de evidencias, offline e voluntaria.
Pairwise HMAC authenticates a shared key, not independent provenance.
"""
import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import tempfile
import time

MAX_FILE=4096
MAX_RECORDS=256
MAX_TTL=600
KINDS=("auth.failure","service.change","firewall.change","audit.clear","coverage.gap")
ID=re.compile(r"[a-z0-9][a-z0-9_-]{0,31}",re.ASCII)
HEX=re.compile(r"[0-9a-f]{32}",re.ASCII)
TAG=re.compile(r"[0-9a-f]{64}",re.ASCII)

def canonical(obj):
    return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False).encode("ascii")

def strict_json(data):
    if not isinstance(data,bytes) or not 1<=len(data)<=MAX_FILE:
        raise ValueError("file limit / limite do arquivo")
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result:
                raise ValueError("duplicate field / campo duplicado")
            result[k]=v
        return result
    return json.loads(data.decode("ascii"),object_pairs_hook=unique)

def valid_id(value):
    return isinstance(value,str) and ID.fullmatch(value) is not None

def make_pair(a,b):
    if not valid_id(a) or not valid_id(b) or a==b:
        raise ValueError("invalid peer IDs / IDs invalidos")
    key=secrets.token_hex(32)
    return tuple({"schema":"uim.pair.v1","local":x,"peer":y,"key":key} for x,y in ((a,b),(b,a)))

def config(raw):
    obj=strict_json(raw)
    if not isinstance(obj,dict) or set(obj)!={"schema","local","peer","key"} or obj["schema"]!="uim.pair.v1":
        raise ValueError("invalid pair / par invalido")
    if not valid_id(obj["local"]) or not valid_id(obj["peer"]) or obj["local"]==obj["peer"] or not isinstance(obj["key"],str) or not TAG.fullmatch(obj["key"]):
        raise ValueError("invalid pair / par invalido")
    return obj

def auth(key,payload):
    return hmac.new(bytes.fromhex(key),b"UIM-cooperative-v1\x00"+canonical(payload),hashlib.sha256).hexdigest()

def export(cfg,kind,now=None,ttl=300):
    if kind not in KINDS or type(ttl) is not int or not 1<=ttl<=MAX_TTL:
        raise ValueError("invalid report / relato invalido")
    now=int(time.time()) if now is None else now
    if type(now) is not int or not 0<=now<=2**40:
        raise ValueError("invalid time / hora invalida")
    payload={"schema":"uim.evidence.v1","id":secrets.token_hex(16),"sender":cfg["local"],"recipient":cfg["peer"],"kind":kind,"origin":"operator_reported","issued":now,"expires":now+ttl}
    return canonical({"payload":payload,"tag":auth(cfg["key"],payload)})

def verify(cfg,raw,now=None):
    now=int(time.time()) if now is None else now
    obj=strict_json(raw)
    if not isinstance(obj,dict) or set(obj)!={"payload","tag"} or not isinstance(obj["tag"],str) or not TAG.fullmatch(obj["tag"]):
        raise ValueError("invalid envelope / envelope invalido")
    p=obj["payload"]
    if not isinstance(p,dict) or set(p)!={"schema","id","sender","recipient","kind","origin","issued","expires"}:
        raise ValueError("invalid payload / dados invalidos")
    if p["schema"]!="uim.evidence.v1" or not isinstance(p["id"],str) or not HEX.fullmatch(p["id"]) or p["sender"]!=cfg["peer"] or p["recipient"]!=cfg["local"] or p["kind"] not in KINDS or p["origin"]!="operator_reported":
        raise ValueError("scope rejected / escopo rejeitado")
    i,x=p["issued"],p["expires"]
    if type(i) is not int or type(x) is not int or not 0<=i<=2**40 or not 1<=x-i<=MAX_TTL or i>now+30 or x<=now:
        raise ValueError("expired or future evidence / evidencia expirada ou futura")
    if not hmac.compare_digest(auth(cfg["key"],p),obj["tag"]):
        raise ValueError("authentication failed / autenticacao falhou")
    return p

class Memory:
    """Bounded local metadata, no raw logs or IP addresses / metadados locais limitados."""
    def __init__(self,path,local,limit=MAX_RECORDS):
        if not valid_id(local) or type(limit) is not int or not 1<=limit<=MAX_RECORDS:
            raise ValueError("invalid memory / memoria invalida")
        self.local=local
        self.limit=limit
        self.db=sqlite3.connect(str(path),timeout=3)
        try:
            self.db.execute("PRAGMA trusted_schema=OFF")
            self.db.execute("PRAGMA journal_mode=DELETE")
            self.db.execute("PRAGMA max_page_count=512")
            self.db.execute("CREATE TABLE IF NOT EXISTS metadata (slot INTEGER PRIMARY KEY CHECK(slot=1), local TEXT NOT NULL, last_now INTEGER NOT NULL)")
            self.db.execute("CREATE TABLE IF NOT EXISTS evidence (sender TEXT NOT NULL, id TEXT NOT NULL, kind TEXT NOT NULL, expires INTEGER NOT NULL, PRIMARY KEY(sender,id))")
            self.db.execute("CREATE TABLE IF NOT EXISTS revoked (peer TEXT PRIMARY KEY NOT NULL)")
            self.db.execute("INSERT OR IGNORE INTO metadata VALUES(1,?,0)",(local,))
            if self.db.execute("SELECT local FROM metadata WHERE slot=1").fetchone()!=(local,):
                raise ValueError("memory identity mismatch / identidade divergente")
            self.db.commit()
        except BaseException:
            self.db.close()
            raise

    def close(self):
        self.db.close()

    def _advance(self,now):
        previous=self.db.execute("SELECT last_now FROM metadata WHERE slot=1").fetchone()[0]
        if type(now) is not int or not 0<=now<=2**40 or now<previous:
            raise ValueError("clock rollback / relogio retrocedeu")
        self.db.execute("UPDATE metadata SET last_now=? WHERE slot=1",(now,))
        self.db.execute("DELETE FROM evidence WHERE expires<=?",(now,))

    def admit(self,cfg,raw,now=None):
        now=int(time.time()) if now is None else now
        if cfg["local"]!=self.local:
            raise ValueError("local mismatch / identidade local divergente")
        p=verify(cfg,raw,now)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self._advance(now)
            if self.db.execute("SELECT 1 FROM revoked WHERE peer=?",(p["sender"],)).fetchone():
                return "revoked"
            if self.db.execute("SELECT 1 FROM evidence WHERE sender=? AND id=?",(p["sender"],p["id"])).fetchone():
                return "duplicate"
            if self.db.execute("SELECT count(*) FROM evidence").fetchone()[0]>=self.limit:
                return "capacity_rejected"
            self.db.execute("INSERT INTO evidence VALUES(?,?,?,?)",(p["sender"],p["id"],p["kind"],p["expires"]))
        return "accepted"

    def revoke(self,peer):
        """Local persistent deny list; no remote command / Lista local persistente."""
        if not valid_id(peer) or peer==self.local:
            raise ValueError("invalid peer / par invalido")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if not self.db.execute("SELECT 1 FROM revoked WHERE peer=?",(peer,)).fetchone():
                if self.db.execute("SELECT count(*) FROM revoked").fetchone()[0]>=MAX_RECORDS:
                    raise ValueError("revocation capacity / capacidade de revogacao")
                self.db.execute("INSERT INTO revoked VALUES(?)",(peer,))
            self.db.execute("DELETE FROM evidence WHERE sender=?",(peer,))

    def status(self,now=None):
        now=int(time.time()) if now is None else now
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self._advance(now)
            rows=self.db.execute("SELECT kind,count(*),count(DISTINCT sender) FROM evidence GROUP BY kind ORDER BY kind").fetchall()
            revoked=self.db.execute("SELECT count(*) FROM revoked").fetchone()[0]
        return {"schema":"uim.cooperative.status.v1","active_reports":sum(row[1] for row in rows),"revoked_peers":revoked,"categories":[{"kind":k,"reports":n,"distinct_peer_labels":s} for k,n,s in rows],"proposal":"review_locally" if rows else "observe","independent_corroboration_verified":False,"action":"none","applied":False,"notification":"local_report_only"}

def bounded_read(path):
    with Path(path).open("rb") as file:
        data=file.read(MAX_FILE+1)
    if len(data)>MAX_FILE:
        raise ValueError("file limit / limite do arquivo")
    return data

def exclusive_write(path,data):
    fd=os.open(str(path),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"wb") as file:
        file.write(data)

def demo():
    a,b=make_pair("lab-a","lab-b")
    with tempfile.TemporaryDirectory() as tmp:
        store=Memory(Path(tmp)/"memory.db","lab-b")
        try:
            raw=export(a,"auth.failure",100)
            first=store.admit(b,raw,101)
            repeat=store.admit(b,raw,102)
            return {"first":first,"repeat":repeat,"status":store.status(102),"synthetic":True,"persistent_demo_only":True}
        finally:
            store.close()

def main():
    p=argparse.ArgumentParser(description="Offline cooperative evidence / Evidencia cooperativa offline")
    sub=p.add_subparsers(dest="role",required=True)
    sub.add_parser("demo")
    pair=sub.add_parser("pair-create")
    pair.add_argument("a")
    pair.add_argument("b")
    pair.add_argument("--directory",required=True)
    send=sub.add_parser("export")
    send.add_argument("--pair",required=True)
    send.add_argument("--kind",choices=KINDS,required=True)
    send.add_argument("--out",required=True)
    receive=sub.add_parser("import")
    receive.add_argument("--pair",required=True)
    receive.add_argument("--input",required=True)
    receive.add_argument("--db",required=True)
    status=sub.add_parser("status")
    status.add_argument("--local",required=True)
    status.add_argument("--db",required=True)
    revoke=sub.add_parser("revoke")
    revoke.add_argument("--local",required=True)
    revoke.add_argument("--peer",required=True)
    revoke.add_argument("--db",required=True)
    args=p.parse_args()
    try:
        if args.role=="demo":
            print(json.dumps(demo()))
        elif args.role=="pair-create":
            a,b=make_pair(args.a,args.b)
            directory=Path(args.directory)
            # New private directory; Windows inherits parent ACL, not guaranteed private.
            directory.mkdir(mode=0o700,parents=False,exist_ok=False)
            exclusive_write(directory/(args.a+".json"),canonical(a))
            exclusive_write(directory/(args.b+".json"),canonical(b))
            print("Pair files created; protect and distribute privately / Arquivos criados; proteja e distribua privadamente")
        elif args.role=="export":
            cfg=config(bounded_read(args.pair))
            exclusive_write(args.out,export(cfg,args.kind))
            print("Operator-reported evidence exported / Evidencia relatada pelo operador exportada")
        else:
            cfg=config(bounded_read(args.pair)) if args.role=="import" else None
            store=Memory(args.db,cfg["local"] if cfg else args.local)
            try:
                if args.role=="revoke":
                    store.revoke(args.peer)
                result=store.admit(cfg,bounded_read(args.input)) if cfg else None
                print(json.dumps({"admission":result,"status":store.status()}))
                if result in ("capacity_rejected","revoked"):
                    return 2
            finally:
                store.close()
        return 0
    except (ValueError,OSError,sqlite3.Error,RecursionError,TypeError):
        print("Operation rejected; review local files, trust and clock / Operacao rejeitada; revise arquivos locais, confianca e relogio")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
