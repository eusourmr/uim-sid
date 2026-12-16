"""Read-only Windows APIs / APIs Windows somente leitura."""
import ctypes as C
from ctypes import wintypes as W
import os
import xml.etree.ElementTree as ET

NS = "{http://schemas.microsoft.com/win/2004/08/events/event}"
IDS = {"Security": (4625, 4946, 4947, 4948, 1102), "System": (7040, 7045)}
LIMIT = 128
MAX_XML = 262144

def event(kind, **fields):
    return dict(schema="uim.event.v1", type=kind, **fields)

def parse_xml(text, channel):
    root = ET.fromstring(text)
    system = root.find(NS+"System")
    if system is None:
        raise ValueError("missing System / System ausente")
    rid = int(system.findtext(NS+"EventRecordID"))
    eid = int(system.findtext(NS+"EventID"))
    provider = system.find(NS+"Provider")
    name = provider.get("Name") if provider is not None else None
    actual = system.findtext(NS+"Channel")
    if actual != channel or rid < 1:
        raise ValueError("invalid channel or record / canal ou registro invalido")
    result = None
    if channel == "Security" and name == "Microsoft-Windows-Security-Auditing":
        if eid == 4625:
            ip = None
            for field in root.findall(NS+"EventData/"+NS+"Data"):
                if field.get("Name") == "IpAddress":
                    ip = field.text
                    break
            result = event("auth.failure", source=ip, event_id=eid)
        elif eid in (4946,4947,4948):
            result = event("firewall.change", event_id=eid)
    elif channel == "Security" and name == "Microsoft-Windows-Eventlog" and eid == 1102:
        result = event("audit.clear", event_id=eid)
    elif channel == "System" and name == "Service Control Manager" and eid in (7040,7045):
        result = event("service.change", event_id=eid)
    return rid, result

class EventLog:
    def __init__(self):
        if os.name != "nt":
            raise OSError("Windows only / somente Windows")
        self.dll = C.WinDLL("wevtapi", use_last_error=True)
        h, d, p = W.HANDLE, W.DWORD, C.c_void_p
        self.dll.EvtQuery.argtypes = [h, W.LPCWSTR, W.LPCWSTR, d]
        self.dll.EvtQuery.restype = h
        self.dll.EvtNext.argtypes = [h, d, C.POINTER(h), d, d, C.POINTER(d)]
        self.dll.EvtNext.restype = W.BOOL
        self.dll.EvtRender.argtypes = [h, h, d, d, p, C.POINTER(d), C.POINTER(d)]
        self.dll.EvtRender.restype = W.BOOL
        self.dll.EvtClose.argtypes = [h]
        self.dll.EvtClose.restype = W.BOOL

    def render(self, handle):
        used, count = W.DWORD(), W.DWORD()
        ok = self.dll.EvtRender(None, handle, 1, 0, None, C.byref(used), C.byref(count))
        if not ok and C.get_last_error() != 122:
            raise C.WinError(C.get_last_error())
        if not 2 <= used.value <= MAX_XML or used.value % 2:
            raise ValueError("event size limit / limite de tamanho")
        buf = C.create_unicode_buffer(used.value // C.sizeof(C.c_wchar))
        if not self.dll.EvtRender(None, handle, 1, C.sizeof(buf), buf, C.byref(used), C.byref(count)):
            raise C.WinError(C.get_last_error())
        return buf.value

    def read(self, channel, query="*", limit=1, newest=False):
        if channel not in IDS or not 1 <= limit <= LIMIT:
            raise ValueError("invalid query / consulta invalida")
        handle = self.dll.EvtQuery(None, channel, query, 1 | (0x200 if newest else 0x100))
        if not handle:
            raise C.WinError(C.get_last_error())
        rows = []
        try:
            for _ in range(limit):
                item, returned = W.HANDLE(), W.DWORD()
                ok = self.dll.EvtNext(handle, 1, C.byref(item), 2000, 0, C.byref(returned))
                if not ok:
                    error = C.get_last_error()
                    if error == 259:
                        break
                    raise C.WinError(error)
                try:
                    rows.append(parse_xml(self.render(item), channel))
                finally:
                    self.dll.EvtClose(item)
        finally:
            self.dll.EvtClose(handle)
        return rows

class Sensor:
    def __init__(self, backend, channels=None):
        self.backend = backend
        self.channels = tuple(IDS if channels is None else channels)
        if not self.channels or any(c not in IDS for c in self.channels):
            raise ValueError('invalid channels / canais invalidos')
        self.cursor = {}
        self.failed = set()

    def poll(self):
        output = []
        for channel in self.channels:
            ids = IDS[channel]
            def status(value, **fields):
                output.append(event("sensor.status", channel=channel, status=value, **fields))
            try:
                newest = self.backend.read(channel, newest=True)
                high = newest[0][0] if newest else 0
                if channel not in self.cursor:
                    self.cursor[channel] = high
                    status("ready")
                    if channel in self.failed:
                        status("recovered")
                        status("gap")
                    self.failed.discard(channel)
                    continue
                if channel in self.failed:
                    status("recovered")
                    status("gap")
                    self.failed.discard(channel)
                low = self.backend.read(channel)
                low_id = low[0][0] if low else 0
                if high < self.cursor[channel] or (low_id and low_id > self.cursor[channel]+1):
                    status("gap")
                    self.cursor[channel] = max(0, low_id-1)
                if high <= self.cursor[channel]:
                    continue
                condition = " or ".join("EventID="+str(i) for i in ids)
                query = "*[System[(EventRecordID > %d) and (EventRecordID <= %d) and (%s)]]" % (self.cursor[channel], high, condition)
                rows = self.backend.read(channel, query, LIMIT)
                for rid, item in rows:
                    if not self.cursor[channel] < rid <= high:
                        raise ValueError("invalid ordering / ordem invalida")
                    if item is not None:
                        output.append(item)
                    self.cursor[channel] = rid
                if len(rows) < LIMIT:
                    self.cursor[channel] = high
            except (OSError, ValueError, TypeError, ET.ParseError) as exc:
                if channel not in self.failed:
                    code = getattr(exc, "winerror", None)
                    status("unavailable", error_code=code if isinstance(code,int) else None)
                    status("gap")
                self.failed.add(channel)
        return output

def elevated():
    if os.name != "nt":
        return False
    fn = C.WinDLL("shell32").IsUserAnAdmin
    fn.argtypes, fn.restype = [], W.BOOL
    return bool(fn())

def tcp_profile():
    """Aggregate established sockets by PID, discard identifiers / Agrega TCP por PID, descarta identificadores."""
    fn = C.WinDLL("iphlpapi").GetExtendedTcpTable
    fn.argtypes = [C.c_void_p, C.POINTER(W.DWORD), W.BOOL, W.ULONG, C.c_int, W.ULONG]
    fn.restype = W.DWORD
    owners = {}
    for family, stride, offset in ((2,24,0),(23,56,48)):
        size = W.DWORD()
        rc = fn(None,C.byref(size),False,family,5,0)
        if rc != 122:
            raise C.WinError(rc)
        for _ in range(3):
            if not 4 <= size.value <= 8*1024*1024:
                raise ValueError("TCP table capacity / capacidade tabela TCP")
            buf = C.create_string_buffer(size.value)
            rc = fn(buf,C.byref(size),False,family,5,0)
            if rc == 122:
                continue
            if rc:
                raise C.WinError(rc)
            raw = memoryview(buf).cast("B")
            count = int.from_bytes(raw[:4],"little")
            if 4+count*stride > min(len(raw),size.value):
                raise ValueError("invalid TCP table / tabela TCP invalida")
            for i in range(count):
                row=4+i*stride
                if int.from_bytes(raw[row+offset:row+offset+4],"little")==5:
                    pid=int.from_bytes(raw[row+stride-4:row+stride],"little")
                    owners[pid]=owners.get(pid,0)+1
            break
        else:
            raise OSError("TCP table changed / tabela TCP alterada")
    return {"established_tcp":sum(owners.values()),"process_count":len(owners),"largest_process_connections":max(owners.values(),default=0)}

def tcp_count():
    return tcp_profile()["established_tcp"]

def working_set():
    class Counters(C.Structure):
        _fields_ = [("cb",W.DWORD),("faults",W.DWORD)] + [(n,C.c_size_t) for n in ("peak","working","quota_peak_paged","quota_paged","quota_peak_nonpaged","quota_nonpaged","pagefile","peak_pagefile")]
    kernel = C.WinDLL("kernel32")
    kernel.GetCurrentProcess.argtypes = []
    kernel.GetCurrentProcess.restype = W.HANDLE
    fn = C.WinDLL("psapi",use_last_error=True).GetProcessMemoryInfo
    fn.argtypes = [W.HANDLE,C.POINTER(Counters),W.DWORD]
    fn.restype = W.BOOL
    counters = Counters()
    counters.cb = C.sizeof(counters)
    if not fn(kernel.GetCurrentProcess(),C.byref(counters),counters.cb):
        raise C.WinError(C.get_last_error())
    return counters.working

if __name__ == "__main__":
    import argparse, json, time
    p = argparse.ArgumentParser(description="Read-only Windows sensor / Sensor Windows somente leitura")
    p.add_argument("--once",action="store_true",help="Probe and exit / Consultar e sair")
    p.add_argument("--interval",type=int,choices=range(2,61),default=5)
    a = p.parse_args()
    try:
        sensor = Sensor(EventLog())
        while True:
            for item in sensor.poll()+[event("sensor.heartbeat")]:
                print(json.dumps(item,ensure_ascii=True),flush=True)
            if a.once:
                break
            time.sleep(a.interval)
    except KeyboardInterrupt:
        pass
    except OSError:
        raise SystemExit("Windows event API unavailable / API de eventos indisponivel")
