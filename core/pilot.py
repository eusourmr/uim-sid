"""Explicit cooperative pilot; no automatic trust or OS action."""
import argparse
import json
import os
from pathlib import Path
import sqlite3
import sys
from contextlib import closing
import cooperative as c
import trust as t
import transport as tr
from outbox import Outbox

PEERS=8
REPORTS=8
REPO=Path(__file__).resolve().parent.parent

def root_path(directory):
    p=Path(directory).expanduser().absolute()
    real=p.resolve()
    if real==REPO or REPO in real.parents or p.is_symlink():
        raise ValueError("private directory outside repository required")
    return p

def location(directory):
    p=root_path(directory)
    if getattr(p.lstat(),"st_file_attributes",0)&0x400 or not p.is_dir():
        raise ValueError("private directory required")
    if os.name!="nt" and (p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077):
        raise ValueError("private directory mode 700 required")
    return p

def file(root,name,required=True):
    p=root/name
    if p.is_symlink() or (p.exists() and (getattr(p.lstat(),"st_file_attributes",0)&0x400 or not p.is_file())):
        raise ValueError("linked or nonregular file")
    if required and not p.is_file():
        raise ValueError("missing pilot file")
    return p

def store_at(root,local,required=True):
    return t.Store(file(root,"pilot-trust.db",required),local["fingerprint"],peer_limit=PEERS,report_limit=REPORTS)

def initialize(directory,password):
    p=root_path(directory)
    t.key_generate(p,password)
    root=location(p)
    key=t.load_private(c.bounded_read(file(root,"identity.private.pem")),password)
    c.exclusive_write(file(root,"identity.cert.pem",False),tr.certificate(key))
    local=t.parse_public(c.bounded_read(file(root,"identity.public.json")))
    with closing(store_at(root,local,False)):
        pass
    with closing(Outbox(file(root,"pilot-queue.db",False),local)):
        pass
    return {"fingerprint":local["fingerprint"],"share_only":["identity.public.json","identity.cert.pem"],"action":"none"}

def run(a):
    if a.role=="demo":
        return tr.demo()
    if a.role=="init":
        return initialize(a.directory,t.password(True))
    root=location(a.directory)
    local=t.parse_public(c.bounded_read(file(root,"identity.public.json")))
    with closing(store_at(root,local)) as store, closing(Outbox(file(root,"pilot-queue.db"),local)) as queue:
        if a.role=="status":
            return {"memory":store.status(),"queue":queue.status(),"action":"none","applied":False}
        if a.role=="enroll":
            public=t.parse_public(c.bounded_read(a.peer_public))
            cert,_=tr.cert_record(c.bounded_read(a.peer_cert))
            if public!=cert:
                raise ValueError("public key and certificate differ")
            return {"result":store.enroll(c.canonical(public),a.expected),"action":"none"}
        if a.role=="revoke":
            store.revoke(a.peer)
            return {"result":"revoked","action":"none"}
        peer,_=tr.cert_record(c.bounded_read(a.peer_cert))
        tr.active_peer(store,peer)
        if a.role=="queue":
            key=t.load_private(c.bounded_read(file(root,"identity.private.pem")),t.password())
            if t.public_record(key.public_key())!=local:
                raise ValueError("local key mismatch")
            result=queue.add(t.sign(key,peer["fingerprint"],a.kind),peer["fingerprint"])
            return {"result":result,"queue":queue.status(),"action":"none"}
        host=tr.address(a.host,a.allow_lan)
        if not 1024<=a.port<=65535:
            raise ValueError("invalid port")
        ctx=tr.context(store,file(root,"identity.private.pem"),file(root,"identity.cert.pem"),a.peer_cert,t.password(),a.role=="receive")
        if a.role=="receive":
            with tr.listener_socket(host,a.port) as listener:
                return tr.serve(listener,store,*ctx)
        claimed=queue.claim(peer["fingerprint"])
        if not claimed:
            return {"result":"nothing_due","queue":queue.status(),"action":"none"}
        receipt=tr.connect(host,a.port,store,*ctx,[row[1] for row in claimed])
        queue.complete(peer["fingerprint"],claimed,receipt)
        return {"receipt":receipt,"queue":queue.status(),"action":"none"}

def parser():
    p=argparse.ArgumentParser(description="Authorized cooperative pilot / Piloto cooperativo autorizado")
    sub=p.add_subparsers(dest="role",required=True)
    sub.add_parser("demo",help="Temporary loopback / Loopback temporario")
    for role in ("init","enroll","status","revoke","queue","receive","flush"):
        s=sub.add_parser(role)
        s.add_argument("--directory",required=True)
        if role in ("enroll","queue","receive","flush"):
            s.add_argument("--peer-cert",required=True)
        if role=="enroll":
            s.add_argument("--peer-public",required=True)
            s.add_argument("--expected",required=True,help="Independently checked fingerprint / Impressao confirmada independentemente")
        if role=="revoke":
            s.add_argument("--peer",required=True)
        if role=="queue":
            s.add_argument("--kind",choices=c.KINDS,required=True)
        if role in ("receive","flush"):
            s.add_argument("--host",default="127.0.0.1")
            s.add_argument("--allow-lan",action="store_true")
            s.add_argument("--port",type=int,default=48158)
    return p

def main(argv=None):
    a=parser().parse_args(argv)
    try:
        if os.name=="nt":
            import windows_native as n
            if n.elevated():
                raise ValueError("ordinary terminal required")
        tr.require()
        result=run(a)
        print(json.dumps(result))
        rows=result.get("receipt",result).get("results",[])
        return 2 if result.get("result")=="capacity_rejected" or any(r["result"]=="capacity_rejected" for r in rows) else 0
    except (OSError,ValueError,TypeError,sqlite3.Error,EOFError,RecursionError,t.getpass.GetPassWarning):
        print("Pilot incomplete or rejected; check private files, trust, clock and network. No OS action. / Piloto incompleto ou recusado; confira arquivos privados, confianca, relogio e rede. Sem acao no SO.",file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
