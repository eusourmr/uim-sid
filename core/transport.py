"""Bounded, explicit mutual TLS exchange / Troca TLS mutua explicita e limitada.
No discovery, public bind, remote command, background service or automatic retry.
"""
import argparse
import datetime
import ipaddress
import json
from pathlib import Path
import socket
import sqlite3
import ssl
import struct
import tempfile
import threading
import time
import cooperative as c
import trust as t

MAX_BATCH=8
MAX_FRAME=4096
TIMEOUT=8
LAN=(ipaddress.ip_network("10.0.0.0/8"),ipaddress.ip_network("172.16.0.0/12"),ipaddress.ip_network("192.168.0.0/16"))

def require():
    t.require()
    if not ssl.HAS_TLSv1_3:
        raise ValueError("TLS 1.3 required / TLS 1.3 exigido")

def address(value,allow_lan=False):
    ip=ipaddress.ip_address(value)
    if ip.version!=4 or not (ip.is_loopback or allow_lan and any(ip in net and ip not in (net.network_address,net.broadcast_address) for net in LAN)):
        raise ValueError("explicit loopback or authorized private IPv4 required / IPv4 local ou privado autorizado exigido")
    return str(ip)

def certificate(key):
    require()
    from cryptography import x509
    from cryptography.x509.oid import NameOID,ExtendedKeyUsageOID
    fp=t.public_record(key.public_key())["fingerprint"]
    name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,fp)])
    now=datetime.datetime.now(datetime.timezone.utc)
    cert=(x509.CertificateBuilder().subject_name(name).issuer_name(name)
          .public_key(key.public_key()).serial_number(x509.random_serial_number())
          .not_valid_before(now-datetime.timedelta(minutes=5)).not_valid_after(now+datetime.timedelta(days=30))
          .add_extension(x509.BasicConstraints(ca=False,path_length=None),critical=True)
          .add_extension(x509.KeyUsage(digital_signature=True,content_commitment=False,key_encipherment=False,data_encipherment=False,key_agreement=False,key_cert_sign=False,crl_sign=False,encipher_only=False,decipher_only=False),critical=True)
          .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH,ExtendedKeyUsageOID.CLIENT_AUTH]),critical=False)
          .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()),critical=False)
          .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(key.public_key()),critical=False)
          .sign(key,None))
    return cert.public_bytes(t.ser.Encoding.PEM)

def cert_record(pem):
    require()
    from cryptography import x509
    if not isinstance(pem,bytes) or not 1<=len(pem)<=MAX_FRAME or pem.count(b"-----BEGIN CERTIFICATE-----")!=1:
        raise ValueError("single bounded certificate required / certificado unico limitado exigido")
    cert=x509.load_pem_x509_certificate(pem)
    key=cert.public_key()
    if not isinstance(key,t.Ed25519PublicKey):
        raise ValueError("Ed25519 certificate required / certificado Ed25519 exigido")
    return t.public_record(key),cert.public_bytes(t.ser.Encoding.DER)

def active_peer(store,record):
    fp=record["fingerprint"]
    row=store.db.execute("SELECT public,revoked FROM signed_peers WHERE fp=?",(fp,)).fetchone()
    if row!=(bytes.fromhex(record["public"]),0):
        raise ValueError("peer not trusted / par nao confiavel")

def context(store,private,own_cert,peer_cert,password,server):
    require()
    own,own_der=cert_record(c.bounded_read(own_cert))
    peer,peer_der=cert_record(c.bounded_read(peer_cert))
    if own["fingerprint"]!=store.local or peer["fingerprint"]==store.local:
        raise ValueError("identity mismatch / identidade divergente")
    active_peer(store,peer)
    # Validate private key matches local pinned identity before SSL loads it.
    key=t.load_private(c.bounded_read(private),password)
    if t.public_record(key.public_key())!=own:
        raise ValueError("private certificate mismatch / chave e certificado divergentes")
    ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER if server else ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version=ssl.TLSVersion.TLSv1_3
    # Identity is a pinned key and exact certificate, not a DNS name.
    ctx.check_hostname=False
    ctx.verify_mode=ssl.CERT_REQUIRED
    ctx.load_verify_locations(cadata=c.bounded_read(peer_cert).decode("ascii"))
    ctx.load_cert_chain(str(own_cert),str(private),password=password)
    if server:
        ctx.num_tickets=0
    return ctx,peer,peer_der

def checked(sock,peer_der):
    if sock.version()!="TLSv1.3" or sock.getpeercert(binary_form=True)!=peer_der:
        raise ValueError("certificate pin mismatch / certificado divergente")

def exact(sock,n,deadline):
    if not 0<=n<=MAX_FRAME:
        raise ValueError("frame limit / limite de quadro")
    out=bytearray()
    while len(out)<n:
        remaining=deadline-time.monotonic()
        if remaining<=0:
            raise TimeoutError("exchange timeout / tempo limite")
        sock.settimeout(remaining)
        part=sock.recv(n-len(out))
        if not part:
            raise EOFError("truncated exchange / troca truncada")
        out.extend(part)
    return bytes(out)

def frame(sock,raw,deadline):
    if not 1<=len(raw)<=MAX_FRAME:
        raise ValueError("frame limit / limite de quadro")
    remaining=deadline-time.monotonic()
    if remaining<=0:
        raise TimeoutError("exchange timeout / tempo limite")
    sock.settimeout(remaining)
    sock.sendall(struct.pack("!I",len(raw))+raw)

def read_frame(sock,deadline):
    n=struct.unpack("!I",exact(sock,4,deadline))[0]
    if not 1<=n<=MAX_FRAME:
        raise ValueError("frame limit / limite de quadro")
    return exact(sock,n,deadline)

def receive_exchange(sock,store,peer,peer_der):
    checked(sock,peer_der)
    active_peer(store,peer)
    deadline=time.monotonic()+TIMEOUT
    header=c.strict_json(read_frame(sock,deadline))
    if not isinstance(header,dict) or set(header)!={"schema","count"} or header["schema"]!="uim.transport.v1" or type(header["count"]) is not int or not 1<=header["count"]<=MAX_BATCH:
        raise ValueError("invalid batch / lote invalido")
    results=[]
    for _ in range(header["count"]):
        raw=read_frame(sock,deadline)
        p,_=t.envelope(raw,store.local,int(time.time()))
        if p["sender"]!=peer["fingerprint"]:
            raise ValueError("sender not TLS peer / remetente difere do par TLS")
        result=store.admit(raw)
        if result not in ("accepted","duplicate","capacity_rejected"):
            raise ValueError("admission rejected / admissao rejeitada")
        results.append({"id":p["id"],"result":result})
    frame(sock,c.canonical({"schema":"uim.transport.receipt.v1","results":results}),deadline)
    return {"results":results,"tls":"TLSv1.3","mutual_certificate_verified":True,"action":"none"}

def send_exchange(sock,store,peer,peer_der,reports):
    checked(sock,peer_der)
    active_peer(store,peer)
    if not isinstance(reports,list) or not 1<=len(reports)<=MAX_BATCH:
        raise ValueError("batch limit / limite de lote")
    ids=[]
    for raw in reports:
        p,sig=t.envelope(raw,peer["fingerprint"],int(time.time()))
        if p["sender"]!=store.local:
            raise ValueError("local sender required / remetente local exigido")
        ids.append(p["id"])
    if len(set(ids))!=len(ids):
        raise ValueError("duplicate batch IDs / IDs repetidos no lote")
    deadline=time.monotonic()+TIMEOUT
    frame(sock,c.canonical({"schema":"uim.transport.v1","count":len(reports)}),deadline)
    for raw in reports:
        frame(sock,raw,deadline)
    receipt=c.strict_json(read_frame(sock,deadline))
    if not isinstance(receipt,dict) or set(receipt)!={"schema","results"} or receipt["schema"]!="uim.transport.receipt.v1" or not isinstance(receipt["results"],list) or len(receipt["results"])!=len(ids):
        raise ValueError("invalid receipt / recibo invalido")
    for row,i in zip(receipt["results"],ids):
        if not isinstance(row,dict) or set(row)!={"id","result"} or row["id"]!=i or row["result"] not in ("accepted","duplicate","capacity_rejected"):
            raise ValueError("receipt mismatch / recibo divergente")
    return {"results":receipt["results"],"tls":"TLSv1.3","mutual_certificate_verified":True,"action":"none"}

def listener_socket(host,port):
    listener=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
    try:
        if hasattr(socket,"SO_EXCLUSIVEADDRUSE"):
            listener.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        listener.bind((host,port))
        listener.listen(1)
        listener.settimeout(30)
        return listener
    except BaseException:
        listener.close()
        raise

def serve(listener,store,ctx,peer,der):
    raw,_=listener.accept()
    with raw:
        raw.settimeout(TIMEOUT)
        with ctx.wrap_socket(raw,server_side=True) as sock:
            return receive_exchange(sock,store,peer,der)

def connect(host,port,store,ctx,peer,der,reports):
    with socket.create_connection((host,port),timeout=TIMEOUT) as raw:
        with ctx.wrap_socket(raw,server_hostname=None) as sock:
            return send_exchange(sock,store,peer,der,reports)

def fixture(root,name,password):
    directory=Path(root)/name
    fp=t.key_generate(directory,password)
    private=directory/"identity.private.pem"
    public=directory/"identity.public.json"
    cert=directory/"identity.cert.pem"
    key=t.load_private(c.bounded_read(private),password)
    c.exclusive_write(cert,certificate(key))
    return fp,private,public,cert,key

def demo():
    require()
    pw=b"temporary-lab-only-password"
    with tempfile.TemporaryDirectory() as tmp:
        a=fixture(tmp,"a",pw)
        b=fixture(tmp,"b",pw)
        db_a=Path(tmp)/"a.db"
        db_b=Path(tmp)/"b.db"
        sa=t.Store(db_a,a[0])
        sb=t.Store(db_b,b[0])
        try:
            sa.enroll(c.bounded_read(b[2]),b[0])
            sb.enroll(c.bounded_read(a[2]),a[0])
            ca=context(sa,a[1],a[3],b[3],pw,False)
            cb=context(sb,b[1],b[3],a[3],pw,True)
        finally:
            sb.close()
        result={}
        def run(listener):
            try:
                store=t.Store(db_b,b[0])
                try:
                    result["server"]=serve(listener,store,*cb)
                    result["status"]=store.status()
                finally:
                    store.close()
            except Exception as exc:
                result["error"]=type(exc).__name__
        try:
            with listener_socket("127.0.0.1",0) as listener:
                worker=threading.Thread(target=run,args=(listener,),daemon=True)
                worker.start()
                try:
                    raw=t.sign(a[4],b[0],"auth.failure")
                    client=connect("127.0.0.1",listener.getsockname()[1],sa,*ca,[raw])
                finally:
                    worker.join(40)
                if worker.is_alive() or "server" not in result or "error" in result:
                    raise ValueError("loopback qualification failed / homologacao loopback falhou")
            return {"client":client,"server":result["server"],"memory":result["status"],"loopback":True,"synthetic":True}
        finally:
            sa.close()

def main():
    cli=argparse.ArgumentParser(description="Explicit one-shot TLS cooperation / Cooperacao TLS pontual explicita")
    sub=cli.add_subparsers(dest="role",required=True)
    sub.add_parser("demo")
    cert=sub.add_parser("cert-create");cert.add_argument("--private",required=True);cert.add_argument("--out",required=True)
    for role in ("receive","send"):
        p=sub.add_parser(role)
        p.add_argument("--private",required=True);p.add_argument("--cert",required=True);p.add_argument("--peer-cert",required=True);p.add_argument("--db",required=True)
        p.add_argument("--port",type=int,default=48158)
        p.add_argument("--allow-lan",action="store_true")
        p.add_argument("--host",default="127.0.0.1")
        if role=="send":
            p.add_argument("--input",action="append",required=True)
    a=cli.parse_args()
    try:
        require()
        if a.role=="demo":
            print(json.dumps(demo()))
        elif a.role=="cert-create":
            key=t.load_private(c.bounded_read(a.private),t.password())
            c.exclusive_write(a.out,certificate(key))
            print("Certificate created / Certificado criado")
        else:
            host=address(a.host,a.allow_lan)
            if not 1024<=a.port<=65535 or not Path(a.db).is_file():
                raise ValueError("existing trust store and valid port required / banco existente e porta valida exigidos")
            if a.role=="send" and not 1<=len(a.input)<=MAX_BATCH:
                raise ValueError("batch limit / limite de lote")
            local,_=cert_record(c.bounded_read(a.cert))
            store=t.Store(a.db,local["fingerprint"])
            try:
                ctx=context(store,a.private,a.cert,a.peer_cert,t.password(),a.role=="receive")
                if a.role=="receive":
                    with listener_socket(host,a.port) as listener:
                        print("One authorized connection; 30 s / Uma conexao autorizada; 30 s",flush=True)
                        result=serve(listener,store,*ctx)
                else:
                    result=connect(host,a.port,store,*ctx,[c.bounded_read(p) for p in a.input])
                print(json.dumps(result))
                if any(r["result"]=="capacity_rejected" for r in result["results"]):
                    return 2
            finally:
                store.close()
        return 0
    except (OSError,EOFError,ValueError,TypeError,sqlite3.Error,RecursionError,t.getpass.GetPassWarning):
        print("Exchange rejected or incomplete; no enforcement / Troca recusada ou incompleta; sem intervencao")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
