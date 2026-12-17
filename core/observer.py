"""UIM/SID 0.7.7 local observer / observador local."""
import argparse
from collections import deque
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
import uim
import windows_native as native
import correlation

ROOT = Path(__file__).resolve().parent.parent
FILES = ("core/uim.py","core/windows_native.py","core/observer.py","policy/default.json","windows/sensor.ps1","windows/diagnose.ps1","windows/start.cmd","core/broker.py","core/shield_lab.py","core/session_pair.py","core/emergency.py","core/doctor.py","core/cooperative.py","core/correlation.py","core/trust.py","requirements-trust.txt","core/transport.py","core/history.py","core/dashboard.py","windows/control.cmd","core/resilience.py","core/outbox.py","core/provenance.py","core/selective.py","core/governance.py","rust/Cargo.toml","rust/Cargo.lock","rust/src/lib.rs","rust/src/main.rs","conformance/governance.tsv","conformance/check.py","windows/native.cmd","rust/src/protocol.rs","conformance/protocol.tsv","rust/src/sensor.rs","rust/src/sensor/procfs.rs","rust/src/sensor/windows.rs","rust/src/behavior.rs","rust/src/peer_limits.rs","rust/src/behavior_cli.rs","conformance/behavior.tsv","rust/src/edge.rs","rust/src/evidence.rs","rust/src/evidence_cli.rs","core/interop.py")

def git(*args):
    env = dict(os.environ,GIT_TERMINAL_PROMPT="0")
    return subprocess.run(["git","-C",str(ROOT),*args],stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          timeout=15,check=True,env=env).stdout

def integrity(reference="HEAD"):
    # Local reference is not an authenticated signature / Referencia local nao e assinatura.
    if reference != "HEAD" and not re.fullmatch(r"[0-9a-fA-F]{40}|[0-9a-fA-F]{64}",reference):
        raise ValueError("reference must be commit hash / referencia deve ser hash de commit")
    try:
        commit = git("rev-parse","--verify",reference+"^{commit}").decode("ascii").strip()
        files = []
        for name in FILES:
            expected = git("show",commit+":"+name)
            actual = (ROOT/name).read_bytes()
            normalized = actual.replace(b"\r\n",b"\n")
            expected = expected.replace(b"\r\n",b"\n")
            files.append({"file":name,"match":normalized==expected,"sha256":hashlib.sha256(normalized).hexdigest(),
                          "reference_sha256":hashlib.sha256(expected).hexdigest()})
        return {"status":"match" if all(f["match"] for f in files) else "mismatch",
                "reference":commit,"signature_verified":False,"files":files}
    except (OSError,subprocess.SubprocessError,ValueError):
        return {"status":"unavailable","signature_verified":False}

class Baseline:
    def __init__(self):
        self.samples = deque(maxlen=30)
    def observe(self,count):
        if type(count) is not int or not 0 <= count <= 1000000:
            raise ValueError("invalid sample / amostra invalida")
        prior = list(self.samples)
        result = {"samples":len(prior),"warmup":len(prior)<12,
                  "mean":round(sum(prior)/len(prior),2) if prior else None,
                  "minimum":min(prior) if prior else None,"maximum":max(prior) if prior else None}
        result["deviation"] = ("above_range" if count > max(prior) else "below_range" if count < min(prior) else "within_range") if len(prior)>=12 else "warming_up"
        self.samples.append(count)
        return result

def update_status():
    try:
        local = git("rev-parse","HEAD").decode("ascii").strip()
        remote = git("ls-remote","--exit-code","https://github.com/eusourmr/uim-sid.git","refs/heads/main").decode("ascii").split()
        if len(remote)!=2 or remote[1]!="refs/heads/main" or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}",remote[0]):
            raise ValueError("invalid remote / remoto invalido")
        return {"status":"same" if local==remote[0] else "different","local":local,"remote":remote[0],"installed":False}
    except (OSError,subprocess.SubprocessError,ValueError):
        return {"status":"unavailable","installed":False}

def output(kind,en,pt,**fields):
    return dict(schema="uim.observer.v1",version=uim.VERSION,mode="observe",action="none",
                code=kind,message={"en":en,"pt-BR":pt},**fields)

def emit(value, human=False):
    if not human:
        print(json.dumps(value,ensure_ascii=True),flush=True)
        return
    message=value["message"]
    details={k:v for k,v in value.items() if k not in ("schema","version","mode","action","message","code")}
    print("[%s] %s / %s" % (value["code"],message["en"],message["pt-BR"]),flush=True)
    if details:
        print(json.dumps(details,ensure_ascii=True,indent=2),flush=True)

def main():
    p=argparse.ArgumentParser(description="Local observer / Observador local")
    p.add_argument("--duration",type=int,choices=range(10,3601),metavar="10..3600",help="Bounded benchmark seconds / Segundos de benchmark limitado")
    p.add_argument("--once",action="store_true",help="One sample / Uma amostra")
    p.add_argument("--interval",type=int,choices=range(2,61),default=5)
    p.add_argument("--policy",default=str(ROOT/"policy/default.json"))
    p.add_argument("--check-update",action="store_true",help="Explicit remote check / Consulta remota explicita")
    p.add_argument("--reference",default="HEAD",help="Local Git commit reference / Referencia Git local")
    p.add_argument("--human",action="store_true",help="Readable bilingual output / Saida bilingue legivel")
    p.add_argument("--history",nargs="?",const="default",help="Opt-in local history / Historico local voluntario")
    p.add_argument("--managed-stdin",action="store_true",help="Stop on inherited stdin byte or EOF / Encerrar com byte ou EOF da entrada herdada")
    a=p.parse_args()
    if a.managed_stdin and (not a.duration or a.check_update):
        p.error("managed mode requires bounded observation / modo gerenciado exige observacao limitada")
    def report(value):
        emit(value,a.human)
    if a.check_update:
        report(output("update","Compare commits; no installation.","Comparar commits; sem instalacao.",update=update_status()))
        return 0
    if os.name!="nt":
        p.error("Windows only / Somente Windows")
    if native.elevated():
        p.error("Run observer without elevation; probe sensor separately / Execute observador sem elevacao; teste sensor separadamente")
    try:
        core=uim.Core(**uim.load_policy(a.policy))
        check=integrity(a.reference)
        report(output("integrity","Local reference comparison; not signature verification.","Comparacao local; nao verifica assinatura.",integrity=check))
        if check["status"]=="mismatch":
            return 2
        sensor=native.Sensor(native.EventLog())
    except (OSError,ValueError,RecursionError):
        p.error("Initialization failed / Falha de inicializacao")
    stop=None
    if a.managed_stdin:
        import sys
        import resilience
        stop=resilience.Stop(sys.stdin.buffer)
    baseline=Baseline()
    correlator=correlation.Correlator()
    started=time.monotonic()
    initial_cpu=time.process_time()
    samples=0
    peak_ws=0
    recorder=None
    reason="failed"
    if a.history is not None:
        import history
        recorder=history.Recorder(history.default_path() if a.history=="default" else a.history,"observer",lambda:report(output("history_unavailable","History unavailable; observation continues.","Historico indisponivel; observacao continua.")))
    try:
        while True:
            if stop is not None and stop.requested():
                reason="interrupted"
                break
            for item in sensor.poll():
                result=uim.simulate(core.evaluate(item))
                correlator.decision(result)
                if result["code"]!="observe" or result.get("capacity_eviction"):
                    report(result)
            try:
                profile=native.tcp_profile()
                sample=baseline.observe(profile["established_tcp"])
                correlator.network(profile,sample)
                report(output("network","TCP snapshot; not proof of intrusion.","Amostra TCP; nao comprova invasao.",**profile,baseline=sample))
            except (OSError,ValueError):
                correlator.network(None,{})
                report(output("network_unavailable","Network snapshot unavailable.","Amostra de rede indisponivel."))
            state=correlator.snapshot()
            if state["state_changed"]:
                report(output("correlation","Local review only; no intervention.","Somente revisao local; sem intervencao.",state=state))
            try:
                ws=native.working_set()
            except OSError:
                ws=None
            samples+=1
            if ws is not None:
                peak_ws=max(peak_ws,ws)
            elapsed=max(time.monotonic()-started,0.000001)
            cpu=time.process_time()-initial_cpu
            report(output("health","Observer process only; not proof of coverage.","Somente processo observador; nao comprova cobertura.",
                        working_set_bytes=ws,cpu_seconds=round(cpu,6),elapsed_seconds=round(elapsed,3),
                        average_one_core_cpu_percent=round(100*cpu/elapsed,2) if elapsed>=5 else None,scope="python_observer_process"))
            if recorder is not None:
                recorder.record(state,ws,round(100*cpu/elapsed,2) if elapsed>=5 else None)
            if a.once or (a.duration and elapsed>=a.duration):
                reason="ended"
                break
            delay=min(a.interval,max(0,a.duration-elapsed)) if a.duration else a.interval
            if stop is not None:
                if stop.wait(delay):
                    reason="interrupted"
                    break
            else:
                time.sleep(delay)
    except KeyboardInterrupt:
        reason="interrupted"
    except BrokenPipeError:
        reason="interrupted"
        return 0
    finally:
        if recorder is not None:
            recorder.finish(reason)
    elapsed=time.monotonic()-started
    cpu=time.process_time()-initial_cpu
    report(output("summary","Session summary; no protection claim.","Resumo da sessao; sem alegacao de protecao.",samples=samples,elapsed_seconds=round(elapsed,3),peak_sampled_working_set_bytes=peak_ws or None,cpu_seconds=round(cpu,6),average_one_core_cpu_percent=round(100*cpu/elapsed,2) if elapsed>=5 else None))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
