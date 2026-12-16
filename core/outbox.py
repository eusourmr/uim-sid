"""Bounded persistent signed outbox / Fila persistente assinada limitada."""
import argparse
import json
from pathlib import Path
import sqlite3
import time
import tempfile
import cooperative as c
import trust as t

LIMIT=64
ATTEMPTS=5
BATCH=8

class Outbox:
    def __init__(self,path,local_record):
        t.require()
        self.local=t.parse_public(c.canonical(local_record))
        self.db=sqlite3.connect(str(path),timeout=1)
        try:
            self.db.execute("PRAGMA trusted_schema=OFF")
            self.db.execute("PRAGMA journal_mode=DELETE")
            self.db.execute("PRAGMA max_page_count=512")
            self.db.execute("CREATE TABLE IF NOT EXISTS outbox_meta (slot INTEGER PRIMARY KEY CHECK(slot=1), local TEXT NOT NULL, last_now INTEGER NOT NULL)")
            self.db.execute("CREATE TABLE IF NOT EXISTS outbox (id TEXT PRIMARY KEY, peer TEXT NOT NULL, expires INTEGER NOT NULL, raw BLOB NOT NULL, attempts INTEGER NOT NULL, due INTEGER NOT NULL)")
            self.db.execute("INSERT OR IGNORE INTO outbox_meta VALUES(1,?,0)",(self.local["fingerprint"],))
            if self.db.execute("SELECT local FROM outbox_meta WHERE slot=1").fetchone()!=(self.local["fingerprint"],):
                raise ValueError("identity mismatch / identidade divergente")
            self.db.commit()
        except BaseException:
            self.db.close()
            raise
    def close(self):
        self.db.close()
    def advance(self,now):
        old=self.db.execute("SELECT last_now FROM outbox_meta WHERE slot=1").fetchone()[0]
        if type(now) is not int or not old<=now<=2**40:
            raise ValueError("clock rollback / relogio retrocedeu")
        self.db.execute("UPDATE outbox_meta SET last_now=? WHERE slot=1",(now,))
        self.db.execute("DELETE FROM outbox WHERE expires<=?",(now,))
    def verify(self,raw,peer,now):
        p,sig=t.envelope(raw,peer,now)
        if p["sender"]!=self.local["fingerprint"]:
            raise ValueError("not local report / relato nao local")
        try:
            t.Ed25519PublicKey.from_public_bytes(bytes.fromhex(self.local["public"])).verify(sig,t.DOMAIN+c.canonical(p))
        except t.InvalidSignature as exc:
            raise ValueError("invalid signature / assinatura invalida") from exc
        return p
    def add(self,raw,peer,now=None):
        now=int(time.time()) if now is None else now
        p=self.verify(raw,peer,now)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self.advance(now)
            row=self.db.execute("SELECT raw FROM outbox WHERE id=?",(p["id"],)).fetchone()
            if row:
                if row[0]!=raw:
                    raise ValueError("ID conflict / conflito de ID")
                return "duplicate"
            if self.db.execute("SELECT count(*) FROM outbox").fetchone()[0]>=LIMIT:
                return "capacity_rejected"
            self.db.execute("INSERT INTO outbox VALUES(?,?,?,?,0,?)",(p["id"],peer,p["expires"],raw,now))
        return "queued"
    def claim(self,peer,now=None):
        now=int(time.time()) if now is None else now
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self.advance(now)
            rows=self.db.execute("SELECT id,raw,attempts FROM outbox WHERE peer=? AND due<=? AND attempts<? ORDER BY expires,id LIMIT ?",(peer,now,ATTEMPTS,BATCH)).fetchall()
            result=[]
            for ident,raw,attempts in rows:
                p=self.verify(raw,peer,now)
                if p["id"]!=ident:
                    raise ValueError("stored ID mismatch / ID armazenado divergente")
                delay=max(40,min(240,15*2**attempts))
                self.db.execute("UPDATE outbox SET attempts=?,due=? WHERE id=?",(attempts+1,now+delay,ident))
                result.append((ident,raw,attempts+1))
        return result
    def complete(self,peer,claimed,receipt,now=None):
        # Only call with the receipt returned by authenticated transport.
        now=int(time.time()) if now is None else now
        if not isinstance(receipt,dict) or receipt.get("mutual_certificate_verified") is not True or receipt.get("tls")!="TLSv1.3":
            raise ValueError("authenticated receipt required / recibo autenticado exigido")
        rows=receipt.get("results")
        if not isinstance(rows,list) or len(rows)!=len(claimed):
            raise ValueError("receipt mismatch / recibo divergente")
        for row,(ident,raw,attempt) in zip(rows,claimed):
            if not isinstance(row,dict) or set(row)!={"id","result"} or row["id"]!=ident or row["result"] not in ("accepted","duplicate","capacity_rejected"):
                raise ValueError("receipt mismatch / recibo divergente")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self.advance(now)
            for row,(ident,raw,attempt) in zip(rows,claimed):
                if row["result"] in ("accepted","duplicate"):
                    self.db.execute("DELETE FROM outbox WHERE id=? AND peer=? AND attempts=? AND raw=?",(ident,peer,attempt,raw))
    def status(self,now=None):
        now=int(time.time()) if now is None else now
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self.advance(now)
            total,ready,exhausted=self.db.execute("SELECT count(*),coalesce(sum(attempts<? AND due<=?),0),coalesce(sum(attempts>=?),0) FROM outbox",(ATTEMPTS,now,ATTEMPTS)).fetchone()
        return {"schema":"uim.outbox.v1","queued":total,"ready":ready,"exhausted":exhausted,"waiting":total-ready-exhausted,"max_entries":LIMIT,"max_attempts":ATTEMPTS,"action":"none"}

def demo():
    t.require()
    a,b=t.Ed25519PrivateKey.generate(),t.Ed25519PrivateKey.generate()
    ap=t.public_record(a.public_key());bp=t.public_record(b.public_key())["fingerprint"]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"outbox.db"
        q=Outbox(path,ap)
        try:
            raw=t.sign(a,bp,"auth.failure",100)
            first=q.add(raw,bp,101)
            q.claim(bp,101)
        finally:
            q.close()
        q=Outbox(path,ap)
        try:
            waiting=q.status(102)
            retry=q.claim(bp,141)
            return {"first":first,"after_restart":waiting,"retry_count":len(retry),"same_envelope":retry[0][1]==raw,"synthetic":True,"action":"none"}
        finally:
            q.close()

def main():
    cli=argparse.ArgumentParser(description="Signed persistent outbox / Fila assinada persistente")
    sub=cli.add_subparsers(dest="role",required=True)
    sub.add_parser("demo")
    for role in ("add","status","flush"):
        p=sub.add_parser(role)
        p.add_argument("--queue",required=True);p.add_argument("--local-public",required=True)
        if role in ("add","flush"):
            p.add_argument("--trust-db",required=True);p.add_argument("--peer-cert",required=True)
        if role=="add":
            p.add_argument("--input",required=True)
        if role=="flush":
            p.add_argument("--private",required=True);p.add_argument("--cert",required=True);p.add_argument("--host",default="127.0.0.1");p.add_argument("--allow-lan",action="store_true");p.add_argument("--port",type=int,default=48158)
    a=cli.parse_args()
    try:
        t.require()
        if a.role=="demo":
            print(json.dumps(demo()));return 0
        local=t.parse_public(c.bounded_read(a.local_public))
        q=Outbox(a.queue,local)
        try:
            if a.role=="status":
                print(json.dumps(q.status()));return 0
            import transport as tr
            if not Path(a.trust_db).is_file():
                raise ValueError("existing trust store required / banco de confianca existente exigido")
            peer,der=tr.cert_record(c.bounded_read(a.peer_cert))
            store=t.Store(a.trust_db,local["fingerprint"])
            try:
                tr.active_peer(store,peer)
                if a.role=="add":
                    result=q.add(c.bounded_read(a.input),peer["fingerprint"])
                    print(json.dumps({"result":result,"queue":q.status()}))
                    return 2 if result=="capacity_rejected" else 0
                host=tr.address(a.host,a.allow_lan)
                if not 1024<=a.port<=65535:
                    raise ValueError("invalid port / porta invalida")
                ctx=tr.context(store,a.private,a.cert,a.peer_cert,t.password(),False)
                claimed=q.claim(peer["fingerprint"])
                if not claimed:
                    print(json.dumps({"result":"nothing_due","queue":q.status()}));return 0
                receipt=tr.connect(host,a.port,store,*ctx,[r[1] for r in claimed])
                q.complete(peer["fingerprint"],claimed,receipt)
                print(json.dumps({"receipt":receipt,"queue":q.status()}))
                return 2 if any(r["result"]=="capacity_rejected" for r in receipt["results"]) else 0
            finally:
                store.close()
        finally:
            q.close()
    except (OSError,EOFError,ValueError,TypeError,sqlite3.Error,RecursionError,t.getpass.GetPassWarning):
        print("Queue operation rejected or incomplete; no enforcement / Operacao da fila recusada ou incompleta; sem intervencao")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
