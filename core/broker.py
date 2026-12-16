"""UIM local authenticated read-only sensor bridge / Ponte local autenticada somente leitura.
No commands, no pickle, no automatic elevation, no persistent service.
HMAC authenticates possession of a session secret, not OS identity or log authenticity.
"""
import argparse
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
import session_pair as pairing
import windows_native as native
import correlation
import cooperative
import sqlite3
from pathlib import Path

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
        sock.sendall(nonce+mac(key,b"UIM6-server"+client+nonce))
        verify(mac(key,b"UIM6-client"+client+nonce),exact(sock,32))
    else:
        client=secrets.token_bytes(32)
        sock.sendall(client)
        reply=exact(sock,64)
        nonce=reply[:32]
        verify(mac(key,b"UIM6-server"+client+nonce),reply[32:])
        sock.sendall(mac(key,b"UIM6-client"+client+nonce))
    return mac(key,b"UIM6-session"+client+nonce)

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
    body=seq+payload+mac(key,b"UIM6-frame"+seq+payload)
    return struct.pack("!I",len(body))+body

def decode(key,sequence,body):
    if not 40<len(body)<=MAX_FRAME:
        raise ValueError("invalid frame / quadro invalido")
    seq,payload,tag=body[:8],body[8:-32],body[-32:]
    verify(mac(key,b"UIM6-frame"+seq+payload),tag)
    if struct.unpack("!Q",seq)[0]!=sequence:
        raise ValueError("unexpected sequence / sequencia inesperada")
    return validate_batch(json.loads(payload.decode("ascii")))

def recv_batch(sock,key,sequence):
    length=struct.unpack("!I",exact(sock,4))[0]
    return decode(key,sequence,exact(sock,length))

def control(key,sequence,kind):
    """Authenticated, direction-specific control frame / quadro de controle autenticado."""
    if kind not in (b"C",b"F",b"A",b"S",b"D"):
        raise ValueError("invalid control / controle invalido")
    data=kind+struct.pack("!Q",sequence)
    return data+mac(key,b"UIM6-control"+data)

def read_control(sock,key,sequence,allowed):
    raw=exact(sock,41)
    kind=raw[:1]
    if kind not in allowed:
        raise ValueError("unexpected control / controle inesperado")
    verify(control(key,sequence,kind),raw)
    return kind

def report(code,en,pt,**fields):
    observer.emit(observer.output(code,en,pt,**fields),True)

def peer_context(path,local_id,signed=False):
    if path is None:
        return None
    try:
        if not Path(path).is_file():
            raise ValueError("memory missing / memoria ausente")
        if signed:
            import trust
            local=trust.parse_public(cooperative.bounded_read(local_id))["fingerprint"]
            memory=trust.Store(path,local)
        else:
            memory=cooperative.Memory(path,local_id)
        try:
            return memory.status()
        finally:
            memory.close()
    except (ValueError,OSError,sqlite3.Error):
        return {"schema":"uim.cooperative.unavailable.v1"}

def receive(port,duration=120,peer_db=None,local_id=None,signed=False,history_path=None):
    if native.elevated():
        raise ValueError("Use ordinary terminal / Use terminal comum")
    check=observer.integrity()
    if check["status"]!="match":
        raise ValueError("local integrity required / integridade local exigida")
    core=uim.Core(**uim.load_policy(observer.ROOT/"policy/default.json"))
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
        if os.name=="nt":
            listener.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        listener.bind((HOST,port))
        listener.listen(1)
        listener.settimeout(120)
        with pairing.offer(port) as secret:
            report("broker_waiting","Start the authorized sensor in a separate administrator terminal; 120 s.","Inicie o sensor autorizado em outro terminal administrador; 120 s.")
            conn,_=listener.accept()
            try:
                conn.settimeout(TIMEOUT)
                key=handshake(conn,secret,True)
            except BaseException:
                conn.close()
                raise
        with conn:
            report("broker_connected","Session authenticated; OS identity unverified.","Sessao autenticada; identidade do SO nao verificada.")
            sequence=0
            started=time.monotonic()
            cpu_start=time.process_time()
            peak=0
            coverage="unknown"
            system_status="unknown"
            close_confirmed=False
            close_reason="interrupted"
            local=native.Sensor(native.EventLog(),channels=("System",))
            baseline=observer.Baseline()
            correlator=correlation.Correlator()
            last_state=None
            recorder=None
            if history_path is not None:
                import history
                recorder=history.Recorder(history.default_path() if history_path=="default" else history_path,"broker",lambda:report("history_unavailable","History unavailable; observation continues.","Historico indisponivel; observacao continua."))
            try:
                while True:
                    batch=recv_batch(conn,key,sequence)
                    intent=read_control(conn,key,sequence,(b"C",b"F"))
                    for event in batch:
                        kind=event["type"]
                        if kind=="sensor.status":
                            coverage=event["status"]
                        if kind=="sensor.heartbeat":
                            continue
                        decision=uim.simulate(core.evaluate(event))
                        correlator.decision(decision)
                        decision["transport"]="session_hmac"
                        observer.emit(decision,True)
                    for event in local.poll():
                        if event.get("type")=="sensor.status":
                            system_status=event["status"]
                        decision=uim.simulate(core.evaluate(event))
                        correlator.decision(decision)
                        observer.emit(decision,True)
                    sequence+=1
                    try:
                        profile=native.tcp_profile()
                        sample=baseline.observe(profile["established_tcp"])
                        correlator.network(profile,sample)
                        if sequence==1 or sequence%6==0:
                            report("network","Descriptive TCP sample.","Amostra TCP descritiva.",**profile,baseline=sample)
                    except (OSError,ValueError):
                        correlator.network(None,{})
                        report("network_unavailable","TCP unavailable.","TCP indisponivel.")
                    last_state=correlator.snapshot(peer_context(peer_db,local_id,signed))
                    if last_state["state_changed"] or sequence%6==0:
                        report("correlation","Local review only; no intervention.","Somente revisao local; sem intervencao.",state=last_state)
                    ws=None
                    try:
                        ws=native.working_set()
                        peak=max(peak,ws)
                    except OSError:
                        pass
                    if recorder is not None:
                        age=time.monotonic()-started
                        recorder.record(last_state,ws,round(100*(time.process_time()-cpu_start)/age,2) if age>=5 else None)
                    if sequence==1 or sequence%6==0:
                        report("broker_health","Authenticated heartbeat; coverage separate.","Heartbeat autenticado; cobertura separada.",batches=sequence,security_status=coverage)
                    stop=intent==b"F" or time.monotonic()-started>=duration
                    conn.sendall(control(key,sequence-1,b"S" if stop else b"A"))
                    if stop:
                        close_reason="sensor_requested" if intent==b"F" else "scheduled"
                        read_control(conn,key,sequence-1,(b"D",))
                        close_confirmed=True
                        break
            finally:
                if recorder is not None:
                    recorder.finish("ended" if close_confirmed else "interrupted")
                elapsed=time.monotonic()-started
                cpu=time.process_time()-cpu_start
                report("broker_summary","Session ended; no ongoing coverage.","Sessao encerrada; sem cobertura continua.",batches=sequence,last_security_status=coverage,last_system_status=system_status,close_confirmed=close_confirmed,close_reason=close_reason,last_correlation=last_state,elapsed_seconds=round(elapsed,3),receiver_peak_working_set_bytes=peak or None,receiver_cpu_seconds=round(cpu,6),average_one_core_cpu_percent=round(100*cpu/elapsed,2) if elapsed>=5 else None)
            return 0 if coverage in ("ready","recovered") and system_status in ("ready","recovered") and sequence and close_confirmed else 2

def send(port,interval,once):
    # Elevated code must be reviewed and trusted before execution.
    check=observer.integrity()
    if check["status"]!="match":
        raise ValueError("local integrity required / integridade local exigida")
    if not native.elevated():
        report("privilege_required","Sensor needs an authorized administrator terminal.","Sensor exige terminal administrador autorizado.")
        return 2
    sensor=native.Sensor(native.EventLog(),channels=("Security",))
    first=sensor.poll()
    if not any(x.get("status")=="ready" for x in first):
        report("security_unavailable","Security preflight failed; no connection attempted.","Preflight Security falhou; nenhuma conexao tentada.")
        return 2
    secret=pairing.read(port)
    with socket.create_connection((HOST,port),timeout=5) as conn:
        conn.settimeout(TIMEOUT)
        key=handshake(conn,secret,False)
        sequence=0
        acknowledged=0
        close_confirmed=False
        started=time.monotonic()
        initial_cpu=time.process_time()
        peak=0
        report("sensor_connected","Security preflight passed; read-only sensor.","Preflight Security aprovado; sensor somente leitura.")
        try:
            while True:
                events=(first if sequence==0 else sensor.poll())+[native.event("sensor.heartbeat")]
                conn.sendall(encode(key,sequence,events))
                conn.sendall(control(key,sequence,b"F" if once else b"C"))
                sequence+=1
                reply=read_control(conn,key,sequence-1,(b"A",b"S"))
                acknowledged+=1
                try:
                    peak=max(peak,native.working_set())
                except OSError:
                    pass
                if reply==b"S":
                    conn.sendall(control(key,sequence-1,b"D"))
                    close_confirmed=True
                    return 0
                if once:
                    raise ValueError("final batch not accepted / lote final nao aceito")
                time.sleep(interval)
        finally:
            report("sensor_summary","Sensor session ended.","Sessao do sensor encerrada.",batches=sequence,acknowledged=acknowledged,stop_acknowledged=close_confirmed,elapsed_seconds=round(time.monotonic()-started,3),sensor_peak_working_set_bytes=peak or None,sensor_cpu_seconds=round(time.process_time()-initial_cpu,6))

def main():
    p=argparse.ArgumentParser(description="Local read-only broker / Broker local somente leitura")
    p.add_argument("role",choices=("receive","send"))
    p.add_argument("--port",type=int,default=PORT)
    p.add_argument("--interval",type=int,choices=range(2,11),default=5)
    p.add_argument("--once",action="store_true")
    p.add_argument("--duration",type=int,default=120,choices=range(10,3601),metavar="10..3600")
    p.add_argument("--peer-db",help="Existing private cooperative memory / Memoria cooperativa privada existente")
    p.add_argument("--local-id",help="Local peer label / Rotulo local do par")
    p.add_argument("--signed-db",help="Existing signed trust database / Banco assinado existente")
    p.add_argument("--identity-public",help="Local public identity / Identidade publica local")
    p.add_argument("--history",nargs="?",const="default",help="Opt-in local history / Historico local voluntario")
    a=p.parse_args()
    if a.history is not None and a.role!="receive":
        p.error("history only in receiver / historico apenas no receptor")
    if (a.signed_db is None)!=(a.identity_public is None) or (a.signed_db is not None and (a.role!="receive" or a.peer_db is not None or a.local_id is not None)):
        p.error("signed-db and identity-public require receive and exclude legacy / banco assinado exige receive e exclui legado")
    if (a.peer_db is None)!=(a.local_id is None) or (a.peer_db is not None and (a.role!="receive" or not cooperative.valid_id(a.local_id))):
        p.error("peer-db and local-id require receive / peer-db e local-id exigem receive")
    if os.name!="nt" or not 1024<=a.port<=65535:
        p.error("Windows and valid local port required / Windows e porta local valida exigidos")
    try:
        if a.role=="receive":
            return receive(a.port,a.duration,a.signed_db or a.peer_db,a.identity_public or a.local_id,a.signed_db is not None,a.history)
        return send(a.port,a.interval,a.once)
    except KeyboardInterrupt:
        report("broker_stopped","Session stopped; coverage ended.","Sessao encerrada; cobertura finalizada.")
        return 0
    except FileExistsError:
        report("pair_busy","Existing session offer; stop old sessions before removing stale offer.","Oferta existente; encerre sessoes antigas antes de remover oferta residual.")
        return 2
    except (OSError,EOFError,ValueError,RecursionError):
        report("broker_gap","Session ended or rejected; Security coverage not established.","Sessao encerrada ou rejeitada; cobertura Security nao estabelecida.")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
