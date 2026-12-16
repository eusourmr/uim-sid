"""Windows DPAPI session offer / Oferta de sessao DPAPI Windows.
Same Windows account only; not a defense against compromise of that account.
"""
import ctypes as C
from ctypes import wintypes as W
from contextlib import contextmanager
import json
import os
from pathlib import Path
import secrets
import time

class Blob(C.Structure):
    _fields_=[("cbData",W.DWORD),("pbData",C.POINTER(C.c_ubyte))]

def dpapi(data,protect):
    if os.name!="nt":
        raise OSError("Windows only / Somente Windows")
    if not 1<=len(data)<=8192:
        raise ValueError("invalid blob size / tamanho invalido")
    buf=(C.c_ubyte*len(data)).from_buffer_copy(data)
    source=Blob(len(data),C.cast(buf,C.POINTER(C.c_ubyte)))
    result=Blob()
    dll=C.WinDLL("crypt32",use_last_error=True)
    fn=dll.CryptProtectData if protect else dll.CryptUnprotectData
    fn.argtypes=[C.POINTER(Blob),W.LPCWSTR if protect else C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,W.DWORD,C.POINTER(Blob)]
    fn.restype=W.BOOL
    if not fn(C.byref(source),None,None,None,None,1,C.byref(result)):
        raise C.WinError(C.get_last_error())
    kernel=C.WinDLL("kernel32")
    kernel.LocalFree.argtypes=[C.c_void_p]
    kernel.LocalFree.restype=C.c_void_p
    try:
        if not 1<=result.cbData<=8192:
            raise ValueError("invalid DPAPI output / saida DPAPI invalida")
        return C.string_at(result.pbData,result.cbData)
    finally:
        kernel.LocalFree(result.pbData)

def path():
    root=os.environ.get("LOCALAPPDATA")
    if not root or not Path(root).is_absolute():
        raise ValueError("LOCALAPPDATA unavailable / indisponivel")
    return Path(root)/"UIM-SID-session.dpapi"

def pack(key,port,now):
    if len(key)!=32 or type(port) is not int or not 1024<=port<=65535:
        raise ValueError("invalid offer / oferta invalida")
    return json.dumps({"schema":"uim.session.v1","key":key.hex(),"port":port,"expires":now+120},separators=(",",":")).encode("ascii")

def unpack(data,port,now):
    obj=json.loads(data.decode("ascii"))
    if not isinstance(obj,dict) or set(obj)!={"schema","key","port","expires"} or obj["schema"]!="uim.session.v1" or type(obj["port"]) is not int or obj["port"]!=port or type(obj["expires"]) not in (int,float) or not now<obj["expires"]<=now+125:
        raise ValueError("invalid or expired offer / oferta invalida ou expirada")
    if not isinstance(obj["key"],str) or len(obj["key"])!=64:
        raise ValueError("invalid key / chave invalida")
    key=bytes.fromhex(obj["key"])
    if len(key)!=32:
        raise ValueError("invalid key / chave invalida")
    return key

@contextmanager
def offer(port):
    p=path()
    key=secrets.token_bytes(32)
    encrypted=dpapi(pack(key,port,time.time()),True)
    # Exclusive creation; never overwrite another session / Criacao exclusiva.
    f=p.open("xb")
    try:
        with f:
            f.write(encrypted)
        yield key
    finally:
        try:
            p.unlink()
        except FileNotFoundError:
            pass

def read(port):
    with path().open("rb") as f:
        raw=f.read(8193)
    return unpack(dpapi(raw,False),port,time.time())
