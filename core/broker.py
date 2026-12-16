"""UIM local authenticated read-only sensor bridge / Ponte local autenticada somente leitura.
No commands, no pickle, no automatic elevation, no persistent service.
HMAC authenticates possession of a session secret, not OS identity or log authenticity.
"""
import argparse
import getpass
import hashlib
import hmac
import ipaddress
import json
import os
import secrets
import socket
import struct
import time
import uim
import observer
import windows_native as native

HOST="127.0.0.1"
PORT=48157
MAX_FRAME=65536
MAX_EVENTS=132
TIMEOUT=30

def mac(key, data):
    return hmac.new(key,data,hashlib.sha256).digest()

def exact(sock,n):
    if not 0<=n<=MAX_FRAME:
        raise ValueError("frame size / tamanho")
    chunks=bytearray()
    deadline=time.monotonic()+TIMEOUT
    while len(chunks)<n:
        remaining=deadline-time.monotonic()
        if remaining<=0:
            raise TimeoutError("frame timeout / tempo limite")
        sock.settimeout(remaining)
        chunk=sock.recv(n-len(chunks))
        if not chunk:
            raise EOFError("disconnected / desconectado")
        chunks.extend(chunk)
    return bytes(chunks)

def verify(expected, actual):
    if not hmac.compare_digest(expected,actual):
        raise ValueError("authentication failed / autenticacao falhou")

def handshake(sock,key,server):
    if len(key)!=32:
        raise ValueError("invalid secret / segredo invalido")
    if server:
        client=exact(sock,32)
        nonce=secrets.token_bytes(32)
        sock.sendall(nonce+mac(key,b"UIM5-server"+client+nonce))
        verify(mac(key,b"UIM5-client"+client+nonce),exact(sock,32))
    else:
        client=secrets.token_bytes(32)
        sock.sendall(client)
        reply=exact(sock,64)
        nonce=reply[:32]
        verify(mac(key,b"UIM5-server"+client+nonce),reply[32:])
        sock.sendall(mac(key,b"UIM5-client"+client+nonce))
    return mac(key,b"UIM5-session"+client+nonce)

def validate_batch(events):
    if not isinstance(events,list) or not 1<=len(events)<=MAX_EVENTS:
        raise ValueError("invalid batch / lote invalido")
    for item in events:
        if not isinstance(item,dict) or item.get("schema")!="uim.event.v1":
            raise ValueError("invalid event / evento invalido")
        kind=item.get("type")
        common={"schema","type"}
        if kind=="sensor.heartbeat":
            allowed=common
        elif kind=="sensor.status":
            allowed=common|{"channel","status","error_code"}
            if item.get("channel")!="Security" or item.get("status") not in ("ready","unavailable","gap","recovered"):
                raise ValueError("invalid status / estado invalido")
            err=item.get("error_code")
            if err is not None and (type(err) is not int or not 0<=err<=4294967295):
                raise ValueError("invalid error / erro invalido")
        elif kind=="auth.failure":
            allowed=common|{"source","event_id"}
            source=item.get("source")
            if type(item.get("event_id")) is not int or item["event_id"]!=4625:
                raise ValueError("invalid event ID / ID invalido")
            if source not in (None,"","-"):
                if not isinstance(source,str) or len(source)>64 or "%" in source:
                    raise ValueError("invalid IP / IP invalido")
                ipaddress.ip_address(source)
        elif kind in ("firewall.change","audit.clear"):
            allowed=common|{"event_id"}
            if type(item.get("event_id")) is not int or item["event_id"] not in ((4946,4947,4948) if kind=="firewall.change" else (1102,)):
                raise ValueError("invalid change / alteracao invalida")
        else:
            raise ValueError("event not allowed / evento nao permitido")
        if not set(item)<=allowed:
            raise ValueError("unexpected fields / campos inesperados")
    if events[-1].get("type")!="sensor.heartbeat" or sum(x.get("type")=="sensor.heartbeat" for x in events)!=1:
        raise ValueError("heartbeat required / heartbeat obrigatorio")
    return events

def encode(key,sequence,events):
    validate_batch(events)
    payload=json.dumps(events,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("ascii")
    if len(payload)>MAX_FRAME-40:
        raise ValueError("batch too large / lote grande")
    seq=struct.pack("!Q",sequence)
    body=seq+payload+mac(key,b"UIM5-frame"+seq+payload)
    return struct.pack("!I",len(body))+body

def decode(key,sequence,body):
    if not 40<len(body)<=MAX_FRAME:
        raise ValueError("invalid frame / quadro invalido")
    seq,payload,tag=body[:8],body[8:-32],body[-32:]
    verify(mac(key,b"UIM5-frame"+seq+payload),tag)
    if struct.unpack("!Q",seq)[0]!=sequence:
        raise ValueError("unexpected sequence / sequencia inesperada")
    return validate_batch(json.loads(payload.decode("ascii")))

def recv_batch(sock,key,sequence):
    length=struct.unpack("!I",exact(sock,4))[0]
    return decode(key,sequence,exact(sock,length))

def report(code,en,pt,**fields):
    observer.emit(observer.output(code,en,pt,**fields),True)

def receive(port):
    if native.elevated():
        raise ValueError("Use ordinary terminal / Use terminal comum")
    check=observer.integrity()
    if check["status"]!="match":
        raise ValueError("local integrity required / integridade local exigida")
    core=uim.Core(**uim.load_policy(observer.ROOT/"policy/default.json"))
    secret=secrets.token_bytes(32)
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
        if os.name=="nt":
            listener.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        listener.bind((HOST,port))
        listener.listen(1)
        listener.settimeout(120)
        print("Session secret / Segredo da sessao (do not share / nao compartilhe): "+secret.hex(),flush=True)
        print("Waiting for isolated sensor / Aguardando sensor isolado",flush=True)
        conn,_=listener.accept()
        with conn:
            conn.settimeout(TIMEOUT)
            key=handshake(conn,secret,True)
            report("broker_connected","Session authenticated; OS identity unverified.","Sessao autenticada; identidade do SO nao verificada.")
            sequence=0
            while True:
                for event in recv_batch(conn,key,sequence):
                    decision=uim.simulate(core.evaluate(event))
                    decision["transport"]="session_hmac"
                    observer.emit(decision,True)
                sequence+=1

def send(port,interval,once):
    # Elevated code must be reviewed and trusted before execution.
    check=observer.integrity()
    if check["status"]!="match":
        raise ValueError("local integrity required / integridade local exigida")
    secret=bytes.fromhex(getpass.getpass("Session secret / Segredo da sessao: ").strip())
    if len(secret)!=32:
        raise ValueError("invalid secret / segredo invalido")
    with socket.create_connection((HOST,port),timeout=5) as conn:
        conn.settimeout(TIMEOUT)
        key=handshake(conn,secret,False)
        sensor=native.Sensor(native.EventLog(),channels=("Security",))
        sequence=0
        while True:
            events=sensor.poll()+[native.event("sensor.heartbeat")]
            conn.sendall(encode(key,sequence,events))
            sequence+=1
            if once:
                return
            time.sleep(interval)

def main():
    p=argparse.ArgumentParser(description="Local read-only broker / Broker local somente leitura")
    p.add_argument("role",choices=("receive","send"))
    p.add_argument("--port",type=int,default=PORT)
    p.add_argument("--interval",type=int,choices=range(2,11),default=5)
    p.add_argument("--once",action="store_true")
    a=p.parse_args()
    if os.name!="nt" or not 1024<=a.port<=65535:
        p.error("Windows and valid local port required / Windows e porta local valida exigidos")
    try:
        if a.role=="receive":
            receive(a.port)
        else:
            send(a.port,a.interval,a.once)
        return 0
    except KeyboardInterrupt:
        report("broker_stopped","Session stopped; coverage ended.","Sessao encerrada; cobertura finalizada.")
        return 0
    except (OSError,EOFError,ValueError,RecursionError):
        report("broker_gap","Session ended or rejected; Security coverage not established.","Sessao encerrada ou rejeitada; cobertura Security nao estabelecida.")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
