"""Local lifecycle and report assessment / Ciclo local e avaliacao de relatos."""
import threading
import time

class Stop:
    """Private inherited stdin control; EOF also stops a managed observer."""
    def __init__(self,stream):
        self.event=threading.Event()
        self.thread=threading.Thread(target=self._read,args=(stream,),daemon=True)
        self.thread.start()
    def _read(self,stream):
        try:
            # A single byte or EOF means stop. No command interpreter.
            stream.read(1)
        except (OSError,ValueError):
            pass
        finally:
            self.event.set()
    def requested(self):
        return self.event.is_set()
    def wait(self,seconds):
        return self.event.wait(max(0,seconds))

def reasons(snapshot):
    if snapshot is None:
        return ["no_sample"]
    result=[]
    for channel in ("Security","System"):
        if snapshot["channels"][channel] not in ("ready","recovered"):
            result.append(channel+"_gap")
    if snapshot["network"] is None:
        result.append("network_gap")
    if snapshot["peer_state"]=="unavailable":
        result.append("peer_gap")
    if snapshot["local_signals"]:
        result.append("local_signals")
    if snapshot["peer_signals"]:
        result.append("peer_reports")
    if not snapshot["coverage"] and not result:
        result.append("coverage_gap")
    return result or ["no_reported_signal"]

def session_state(session,now):
    if session["lifecycle"]!="reporting":
        return "closed"
    age=now-session["updated"]
    if age<0:
        return "clock_uncertain"
    if age>90:
        return "stale"
    if session["snapshot"] is None:
        return "waiting"
    return "recent"

def demo():
    import io
    stop=Stop(io.BytesIO(b"S"))
    stop.thread.join(1)
    return {"managed_stop":stop.requested(),"stale":session_state({"lifecycle":"reporting","updated":100,"snapshot":{}},191),"action":"none","synthetic":True}
