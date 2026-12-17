"""Explicit offline Ed25519 trust / Confianca Ed25519 offline explicita.
Optional dependency; no custom cryptographic primitive. No automatic enrollment.
"""
import argparse
import getpass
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
import warnings
import cooperative as c

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
    from cryptography.hazmat.primitives import serialization as ser
    from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
    AVAILABLE=True
except ImportError:
    AVAILABLE=False

DOMAIN=b"UIM-SID/evidence/v2/Ed25519\x00"
LIMIT=256
FP=re.compile(r"[0-9a-f]{64}",re.ASCII)
SIG=re.compile(r"[0-9a-f]{128}",re.ASCII)

def require():
    if not AVAILABLE:
        raise ValueError("optional cryptography unavailable / criptografia opcional indisponivel")

def fingerprint(raw):
    if not isinstance(raw,bytes) or len(raw)!=32:
        raise ValueError("invalid public key / chave publica invalida")
    return hashlib.sha256(b"UIM-SID/Ed25519/v1\x00"+raw).hexdigest()

def public_bytes(key):
    require()
    return key.public_bytes(ser.Encoding.Raw,ser.PublicFormat.Raw)

def public_record(key):
    raw=public_bytes(key)
    return {"schema":"uim.identity.v1","algorithm":"Ed25519","public":raw.hex(),"fingerprint":fingerprint(raw)}

def parse_public(raw):
    require()
    p=c.strict_json(raw)
    if not isinstance(p,dict) or set(p)!={"schema","algorithm","public","fingerprint"} or p["schema"]!="uim.identity.v1" or p["algorithm"]!="Ed25519" or not isinstance(p["public"],str) or not FP.fullmatch(p["public"]) or not isinstance(p["fingerprint"],str) or not FP.fullmatch(p["fingerprint"]):
        raise ValueError("invalid identity / identidade invalida")
    data=bytes.fromhex(p["public"])
    if not hmac.compare_digest(fingerprint(data),p["fingerprint"]):
        raise ValueError("fingerprint mismatch / impressao digital divergente")
    Ed25519PublicKey.from_public_bytes(data)
    return p

def key_generate(directory,password):
    require()
    if not isinstance(password,bytes) or not 12<=len(password)<=1024:
        raise ValueError("use long unique passphrase / use senha longa e unica")
    key=Ed25519PrivateKey.generate()
    pem=key.private_bytes(ser.Encoding.PEM,ser.PrivateFormat.PKCS8,ser.BestAvailableEncryption(password))
    record=public_record(key.public_key())
    directory=Path(directory)
    directory.mkdir(mode=0o700,parents=False,exist_ok=False)
    c.exclusive_write(directory/"identity.private.pem",pem)
    c.exclusive_write(directory/"identity.public.json",c.canonical(record))
    return record["fingerprint"]

def load_private(data,password):
    require()
    if not isinstance(data,bytes) or len(data)>4096 or not data.startswith(b"-----BEGIN ENCRYPTED PRIVATE KEY-----"):
        raise ValueError("encrypted PKCS8 required / PKCS8 criptografado exigido")
    try:
        key=ser.load_pem_private_key(data,password=password)
    except (ValueError,TypeError,UnsupportedAlgorithm) as exc:
        raise ValueError("private key rejected / chave privada rejeitada") from exc
    if not isinstance(key,Ed25519PrivateKey):
        raise ValueError("Ed25519 required / Ed25519 exigido")
    return key

def sign(key,recipient,kind,now=None,ttl=300):
    require()
    if not isinstance(key,Ed25519PrivateKey) or not isinstance(recipient,str) or not FP.fullmatch(recipient) or kind not in c.KINDS or type(ttl) is not int or not 1<=ttl<=c.MAX_TTL:
        raise ValueError("invalid evidence / evidencia invalida")
    now=int(time.time()) if now is None else now
    sender=public_record(key.public_key())["fingerprint"]
    if sender==recipient or type(now) is not int or not 0<=now<=2**40:
        raise ValueError("invalid scope / escopo invalido")
    p={"schema":"uim.evidence.v2","algorithm":"Ed25519","id":secrets.token_hex(16),"sender":sender,"recipient":recipient,"kind":kind,"origin":"operator_reported","issued":now,"expires":now+ttl}
    return c.canonical({"payload":p,"signature":key.sign(DOMAIN+c.canonical(p)).hex()})

def envelope(raw,local,now):
    o=c.strict_json(raw)
    if not isinstance(o,dict) or set(o)!={"payload","signature"} or not isinstance(o["signature"],str) or not SIG.fullmatch(o["signature"]):
        raise ValueError("invalid signed envelope / envelope invalido")
    p=o["payload"]
    fields={"schema","algorithm","id","sender","recipient","kind","origin","issued","expires"}
    if not isinstance(p,dict) or set(p)!=fields or p["schema"]!="uim.evidence.v2" or p["algorithm"]!="Ed25519" or p["origin"]!="operator_reported" or p["kind"] not in c.KINDS or not isinstance(p["id"],str) or not c.HEX.fullmatch(p["id"]) or not isinstance(p["sender"],str) or not FP.fullmatch(p["sender"]) or p["sender"]==local or p["recipient"]!=local:
        raise ValueError("invalid signed scope / escopo assinado invalido")
    i,x=p["issued"],p["expires"]
    if type(i) is not int or type(x) is not int or not 0<=i<=2**40 or not 1<=x-i<=c.MAX_TTL or i>now+30 or x<=now:
        raise ValueError("expired or future report / relato expirado ou futuro")
    return p,bytes.fromhex(o["signature"])

class Store:
    """Separate trust database; legacy HMAC cannot downgrade it."""
    def __init__(self,path,local,peer_limit=LIMIT,report_limit=LIMIT):
        require()
        if not isinstance(local,str) or not FP.fullmatch(local):
            raise ValueError("invalid local identity / identidade local invalida")
        if type(peer_limit) is not int or type(report_limit) is not int or not 1<=peer_limit<=LIMIT or not 1<=report_limit<=LIMIT:
            raise ValueError("invalid trust limits")
        self.peer_limit=peer_limit
        self.report_limit=report_limit
        self.local=local
        self.db=sqlite3.connect(str(path),timeout=3)
        try:
            self.db.execute("PRAGMA trusted_schema=OFF")
            self.db.execute("PRAGMA journal_mode=DELETE")
            self.db.execute("PRAGMA max_page_count=512")
            self.db.execute("CREATE TABLE IF NOT EXISTS signed_meta (slot INTEGER PRIMARY KEY CHECK(slot=1), local TEXT NOT NULL, last_now INTEGER NOT NULL)")
            self.db.execute("CREATE TABLE IF NOT EXISTS signed_peers (fp TEXT PRIMARY KEY, public BLOB NOT NULL, revoked INTEGER NOT NULL CHECK(revoked IN (0,1)))")
            self.db.execute("CREATE TABLE IF NOT EXISTS signed_reports (sender TEXT NOT NULL, id TEXT NOT NULL, kind TEXT NOT NULL, expires INTEGER NOT NULL, PRIMARY KEY(sender,id))")
            self.db.execute("INSERT OR IGNORE INTO signed_meta VALUES(1,?,0)",(local,))
            if self.db.execute("SELECT local FROM signed_meta WHERE slot=1").fetchone()!=(local,):
                raise ValueError("local identity mismatch / identidade local divergente")
            self.db.commit()
        except BaseException:
            self.db.close()
            raise

    def close(self):
        self.db.close()

    def _advance(self,now):
        old=self.db.execute("SELECT last_now FROM signed_meta WHERE slot=1").fetchone()[0]
        if type(now) is not int or not 0<=now<=2**40 or now<old:
            raise ValueError("clock rollback / relogio retrocedeu")
        self.db.execute("UPDATE signed_meta SET last_now=? WHERE slot=1",(now,))
        self.db.execute("DELETE FROM signed_reports WHERE expires<=?",(now,))

    def enroll(self,raw,expected):
        record=parse_public(raw)
        fp=record["fingerprint"]
        if not isinstance(expected,str) or not FP.fullmatch(expected) or not hmac.compare_digest(fp,expected) or fp==self.local:
            raise ValueError("verify full fingerprint independently / confirme impressao digital completa independentemente")
        public=bytes.fromhex(record["public"])
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row=self.db.execute("SELECT public,revoked FROM signed_peers WHERE fp=?",(fp,)).fetchone()
            if row:
                if row!=(public,0):
                    raise ValueError("revoked or inconsistent peer / par revogado ou inconsistente")
                return "already_trusted"
            if self.db.execute("SELECT count(*) FROM signed_peers").fetchone()[0]>=self.peer_limit:
                raise ValueError("trust capacity / capacidade de confianca")
            self.db.execute("INSERT INTO signed_peers VALUES(?,?,0)",(fp,public))
        return "trusted"

    def revoke(self,fp):
        if not isinstance(fp,str) or not FP.fullmatch(fp):
            raise ValueError("invalid fingerprint / impressao invalida")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if not self.db.execute("UPDATE signed_peers SET revoked=1 WHERE fp=?",(fp,)).rowcount:
                raise ValueError("unknown peer / par desconhecido")
            self.db.execute("DELETE FROM signed_reports WHERE sender=?",(fp,))

    def admit(self,raw,now=None):
        now=int(time.time()) if now is None else now
        if type(now) is not int or not 0<=now<=2**40:
            raise ValueError("invalid clock / relogio invalido")
        p,signature=envelope(raw,self.local,now)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self._advance(now)
            row=self.db.execute("SELECT public,revoked FROM signed_peers WHERE fp=?",(p["sender"],)).fetchone()
            if not row:
                return "unknown_peer"
            if row[1]:
                return "revoked"
            if fingerprint(row[0])!=p["sender"]:
                raise ValueError("trust store mismatch / registro de confianca divergente")
            try:
                Ed25519PublicKey.from_public_bytes(row[0]).verify(signature,DOMAIN+c.canonical(p))
            except InvalidSignature as exc:
                raise ValueError("invalid signature / assinatura invalida") from exc
            if self.db.execute("SELECT 1 FROM signed_reports WHERE sender=? AND id=?",(p["sender"],p["id"])).fetchone():
                return "duplicate"
            if (self.db.execute("SELECT count(*) FROM signed_reports").fetchone()[0]>=LIMIT or
                    self.db.execute("SELECT count(*) FROM signed_reports WHERE sender=?",(p["sender"],)).fetchone()[0]>=self.report_limit):
                return "capacity_rejected"
            self.db.execute("INSERT INTO signed_reports VALUES(?,?,?,?)",(p["sender"],p["id"],p["kind"],p["expires"]))
        return "accepted"

    def status(self,now=None):
        now=int(time.time()) if now is None else now
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self._advance(now)
            rows=self.db.execute("SELECT r.kind,count(*),count(DISTINCT r.sender) FROM signed_reports r JOIN signed_peers p ON p.fp=r.sender WHERE p.revoked=0 GROUP BY r.kind ORDER BY r.kind").fetchall()
            trusted,revoked=self.db.execute("SELECT count(*)-coalesce(sum(revoked),0),coalesce(sum(revoked),0) FROM signed_peers").fetchone()
        return {"schema":"uim.cooperative.status.v1","trust_model":"ed25519_explicit_pinning","active_reports":sum(r[1] for r in rows),"trusted_keys":trusted,"revoked_keys":revoked,"categories":[{"kind":k,"reports":n,"distinct_peer_labels":s} for k,n,s in rows],"proposal":"review_locally" if rows else "observe","independent_corroboration_verified":False,"action":"none","applied":False,"notification":"local_report_only"}

def demo():
    require()
    a,b=Ed25519PrivateKey.generate(),Ed25519PrivateKey.generate()
    ap,bp=public_record(a.public_key()),public_record(b.public_key())
    with tempfile.TemporaryDirectory() as tmp:
        store=Store(Path(tmp)/"trust.db",bp["fingerprint"])
        try:
            raw=sign(a,bp["fingerprint"],"auth.failure",100)
            unknown=store.admit(raw,101)
            enrolled=store.enroll(c.canonical(ap),ap["fingerprint"])
            accepted=store.admit(raw,101)
            duplicate=store.admit(raw,102)
            before=store.status(102)
            store.revoke(ap["fingerprint"])
            revoked=store.admit(raw,103)
            return {"unknown":unknown,"enrollment":enrolled,"first":accepted,"repeat":duplicate,"after_revocation":revoked,"before":before,"after":store.status(103),"synthetic":True}
        finally:
            store.close()

def password(confirm=False):
    # Refuse getpass fallback to visible input.
    with warnings.catch_warnings():
        warnings.simplefilter("error",getpass.GetPassWarning)
        p=getpass.getpass("Passphrase / Senha: ")
        if confirm and p!=getpass.getpass("Confirm / Confirmar: "):
            raise ValueError("password mismatch / senhas divergentes")
        return p.encode("utf-8")

def main():
    cli=argparse.ArgumentParser(description="Offline signed evidence / Evidencia assinada offline")
    sub=cli.add_subparsers(dest="role",required=True)
    sub.add_parser("demo")
    key=sub.add_parser("keygen");key.add_argument("--directory",required=True)
    fp=sub.add_parser("fingerprint");fp.add_argument("--public",required=True)
    export=sub.add_parser("export");export.add_argument("--private",required=True);export.add_argument("--recipient",required=True);export.add_argument("--kind",choices=c.KINDS,required=True);export.add_argument("--out",required=True)
    for role in ("enroll","import","revoke","status"):
        p=sub.add_parser(role)
        p.add_argument("--local-public",required=True);p.add_argument("--db",required=True)
        if role=="enroll":
            p.add_argument("--peer-public",required=True);p.add_argument("--expected",required=True)
        elif role=="import":
            p.add_argument("--input",required=True)
        elif role=="revoke":
            p.add_argument("--peer",required=True)
    a=cli.parse_args()
    try:
        require()
        if a.role=="demo":
            print(json.dumps(demo()))
        elif a.role=="keygen":
            print(json.dumps({"fingerprint":key_generate(a.directory,password(True))}))
        elif a.role=="fingerprint":
            print(parse_public(c.bounded_read(a.public))["fingerprint"])
        elif a.role=="export":
            key=load_private(c.bounded_read(a.private),password())
            c.exclusive_write(a.out,sign(key,a.recipient,a.kind))
            print("Signed operator report exported / Relato assinado exportado")
        else:
            local=parse_public(c.bounded_read(a.local_public))["fingerprint"]
            store=Store(a.db,local)
            try:
                result=None
                if a.role=="enroll":
                    result=store.enroll(c.bounded_read(a.peer_public),a.expected)
                elif a.role=="import":
                    result=store.admit(c.bounded_read(a.input))
                elif a.role=="revoke":
                    store.revoke(a.peer)
                    result="revoked"
                print(json.dumps({"result":result,"status":store.status()}))
                if a.role=="import" and result not in ("accepted","duplicate"):
                    return 2
            finally:
                store.close()
        return 0
    except (ValueError,OSError,sqlite3.Error,RecursionError,TypeError,getpass.GetPassWarning,EOFError):
        print("Trust operation rejected; check dependency, files, fingerprint and clock / Operacao recusada; revise dependencia, arquivos, impressao digital e relogio")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
