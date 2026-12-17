"""Explicit offline release manifests / Manifestos offline de publicacao.
A verified manifest is not a verified interpreter or a secure installation.
"""
import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import stat
import tempfile
import cooperative as c
import trust as t

DOMAIN=b"UIM-SID/release-manifest/v1/Ed25519\x00"
MAX_MANIFEST=65536
MAX_FILE=8*1024*1024
VERSION=re.compile(r"(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})",re.ASCII)
DIGEST=re.compile(r"[0-9a-f]{64}",re.ASCII)
FILES=[".github/workflows/core-tests.yml",".github/workflows/rust-tests.yml",".gitignore",".nojekyll","BEHAVIOR.en.md","BEHAVIOR.md","CHANGELOG.md","CONTINUITY.en.md","CONTINUITY.md","CONTROL.en.md","CONTROL.md","COOPERATIVE.en.md","COOPERATIVE.md","CORRELATION.en.md","CORRELATION.md","EDGE.en.md","EDGE.md","EMERGENCY.en.md","EMERGENCY.md","INSTALL.en.md","INSTALL.md","INTEROP.en.md","INTEROP.md","LANGUAGES.md","LICENSE","MANIFESTO.en.md","MANIFESTO.md","NATIVE.en.md","NATIVE.md","PILOT.en.md","PILOT.md","PORTABILITY.en.md","PORTABILITY.md","POSITIONING.en.md","POSITIONING.md","PROPOSAL.en.md","PROPOSAL.md","PROTOCOL.en.md","PROTOCOL.md","PROVENANCE.en.md","PROVENANCE.md","README.en.md","README.md","RESILIENCE.en.md","RESILIENCE.md","ROADMAP.en.md","ROADMAP.md","SELECTIVE.en.md","SELECTIVE.md","THREAT-MODEL.en.md","THREAT-MODEL.md","TRANSPORT.en.md","TRANSPORT.md","TRUST.en.md","TRUST.md","assets/logo.webp","assets/site.css","conformance/behavior.tsv","conformance/check.py","conformance/governance.tsv","conformance/protocol.tsv","core/broker.py","core/cooperative.py","core/correlation.py","core/dashboard.py","core/demo.jsonl","core/doctor.py","core/emergency.py","core/governance.py","core/history.py","core/interop.py","core/observer.py","core/outbox.py","core/pilot.py","core/provenance.py","core/resilience.py","core/selective.py","core/session_pair.py","core/shield_lab.py","core/test_uim.py","core/test_v3.py","core/test_v4.py","core/test_v5.py","core/test_v51.py","core/test_v6.py","core/test_v61.py","core/test_v62.py","core/test_v63.py","core/test_v64.py","core/test_v65.py","core/test_v66.py","core/test_v67.py","core/test_v70.py","core/test_v71.py","core/test_v76.py","core/test_v77.py","core/transport.py","core/trust.py","core/uim.py","core/welcome.py","core/windows_native.py","en.html","identity.json","index.html","policy/default.json","requirements-trust.txt","rust/Cargo.lock","rust/Cargo.toml","rust/src/behavior.rs","rust/src/behavior_cli.rs","rust/src/edge.rs","rust/src/evidence.rs","rust/src/evidence_cli.rs","rust/src/lib.rs","rust/src/main.rs","rust/src/peer_limits.rs","rust/src/protocol.rs","rust/src/sensor.rs","rust/src/sensor/procfs.rs","rust/src/sensor/windows.rs","shield.svg","windows/control.cmd","windows/diagnose.ps1","windows/native.cmd","windows/sensor.ps1","windows/start.cmd","windows/welcome.cmd"]
TEXT_EXT={".rs",".toml",".tsv",".py",".md",".json",".txt",".html",".css",".svg",".ps1",".cmd",".yml",".yaml"}
TEXT_NAMES={"Cargo.lock","LICENSE",".gitignore",".nojekyll"}

def version(value):
    if not isinstance(value,str) or not VERSION.fullmatch(value):
        raise ValueError("invalid version / versao invalida")
    return tuple(map(int,value.split(".")))

def safe_stat(path):
    s=path.lstat()
    if stat.S_ISLNK(s.st_mode) or getattr(s,"st_file_attributes",0)&0x400:
        raise ValueError("linked path rejected / caminho vinculado recusado")
    return s

def file_record(root,name):
    root=Path(root).absolute()
    if not stat.S_ISDIR(safe_stat(root).st_mode):
        raise ValueError("invalid root / raiz invalida")
    p=root
    for segment in name.split("/"):
        p=p/segment
        s=safe_stat(p)
    if not stat.S_ISREG(s.st_mode) or s.st_size>MAX_FILE:
        raise ValueError("invalid release file / arquivo invalido")
    with p.open("rb") as stream:
        data=stream.read(MAX_FILE+1)
    if len(data)>MAX_FILE:
        raise ValueError("file limit / limite de arquivo")
    if p.suffix in TEXT_EXT or p.name in TEXT_NAMES:
        data=data.replace(b"\r\n",b"\n")
    return {"path":name,"size":len(data),"sha256":hashlib.sha256(data).hexdigest()}

def manifest(root,release,public):
    version(release)
    p=t.parse_public(c.canonical(public))
    return {"schema":"uim.release.manifest.v1","project":"UIM-SID","version":release,
            "algorithm":"Ed25519","signer":p["fingerprint"],"normalization":"crlf-to-lf-text-v1",
            "files":[file_record(root,name) for name in FILES]}

def parse(raw):
    if not isinstance(raw,bytes) or not 1<=len(raw)<=MAX_MANIFEST:
        raise ValueError("manifest size / tamanho do manifesto")
    def unique(pairs):
        out={}
        for k,v in pairs:
            if k in out:raise ValueError("duplicate field / campo duplicado")
            out[k]=v
        return out
    obj=json.loads(raw.decode("ascii"),object_pairs_hook=unique)
    if not isinstance(obj,dict) or set(obj)!={"manifest","signature"}:
        raise ValueError("invalid envelope / envelope invalido")
    m=obj["manifest"]
    if not isinstance(m,dict) or set(m)!={"schema","project","version","algorithm","signer","normalization","files"} or m["schema"]!="uim.release.manifest.v1" or m["project"]!="UIM-SID" or m["algorithm"]!="Ed25519" or m["normalization"]!="crlf-to-lf-text-v1":
        raise ValueError("invalid manifest / manifesto invalido")
    version(m["version"])
    if not isinstance(m["signer"],str) or not DIGEST.fullmatch(m["signer"]) or not isinstance(obj["signature"],str) or not t.SIG.fullmatch(obj["signature"]):
        raise ValueError("invalid signer / signatario invalido")
    rows=m["files"]
    if not isinstance(rows,list) or len(rows)!=len(FILES):
        raise ValueError("incomplete inventory / inventario incompleto")
    for name,row in zip(FILES,rows):
        if not isinstance(row,dict) or set(row)!={"path","size","sha256"} or row["path"]!=name or type(row["size"]) is not int or not 0<=row["size"]<=MAX_FILE or not isinstance(row["sha256"],str) or not DIGEST.fullmatch(row["sha256"]):
            raise ValueError("invalid inventory / inventario invalido")
    return m,bytes.fromhex(obj["signature"])

def sign(root,release,key):
    t.require()
    m=manifest(root,release,t.public_record(key.public_key()))
    return c.canonical({"manifest":m,"signature":key.sign(DOMAIN+c.canonical(m)).hex()})

def verify(root,raw,public,expected,minimum):
    t.require()
    p=t.parse_public(c.canonical(public))
    if not isinstance(expected,str) or not DIGEST.fullmatch(expected) or not hmac.compare_digest(expected,p["fingerprint"]):
        raise ValueError("independent fingerprint required / impressao independente exigida")
    m,sig=parse(raw)
    if m["signer"]!=expected or version(m["version"])<version(minimum):
        raise ValueError("signer or version rejected / signatario ou versao recusada")
    try:
        t.Ed25519PublicKey.from_public_bytes(bytes.fromhex(p["public"])).verify(sig,DOMAIN+c.canonical(m))
    except t.InvalidSignature as exc:
        raise ValueError("signature invalid / assinatura invalida") from exc
    mismatches=[]
    for row in m["files"]:
        try:
            if file_record(root,row["path"])!=row:mismatches.append(row["path"])
        except (OSError,ValueError):
            mismatches.append(row["path"])
    return {"schema":"uim.release.verification.v1","version":m["version"],"signer":expected,
            "signature_verified":True,"inventory_match":not mismatches,"mismatches":mismatches,
            "files_checked":len(FILES),"extra_files_checked":False,"installation_trusted":False,
            "action":"none"}

def read_manifest(path):
    with Path(path).open("rb") as stream:
        raw=stream.read(MAX_MANIFEST+1)
    if len(raw)>MAX_MANIFEST:raise ValueError("manifest limit / limite do manifesto")
    return raw

def fixture(root):
    for name in FILES:
        p=Path(root)/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(b"fixture\n")

def demo():
    t.require()
    key=t.Ed25519PrivateKey.generate()
    pub=t.public_record(key.public_key())
    with tempfile.TemporaryDirectory() as tmp:
        fixture(tmp)
        raw=sign(tmp,"0.7.6",key)
        good=verify(tmp,raw,pub,pub["fingerprint"],"0.7.6")
        (Path(tmp)/FILES[0]).write_bytes(b"changed")
        bad=verify(tmp,raw,pub,pub["fingerprint"],"0.7.6")
        return {"signature_verified":good["signature_verified"],"inventory_match":good["inventory_match"],
                "tampering_detected":not bad["inventory_match"],"files_checked":good["files_checked"],
                "synthetic":True,"official_release_signed":False,"action":"none"}

def main():
    cli=argparse.ArgumentParser(description="Offline release provenance / Procedencia offline")
    sub=cli.add_subparsers(dest="role",required=True)
    sub.add_parser("demo")
    key=sub.add_parser("keygen");key.add_argument("--directory",required=True)
    s=sub.add_parser("sign");s.add_argument("--root",required=True);s.add_argument("--version",required=True);s.add_argument("--private",required=True);s.add_argument("--out",required=True)
    v=sub.add_parser("verify");v.add_argument("--root",required=True);v.add_argument("--manifest",required=True);v.add_argument("--public",required=True);v.add_argument("--expected",required=True);v.add_argument("--minimum",required=True)
    a=cli.parse_args()
    try:
        t.require()
        if a.role=="demo":print(json.dumps(demo()))
        elif a.role=="keygen":
            print(json.dumps({"fingerprint":t.key_generate(a.directory,t.password(True))}))
        elif a.role=="sign":
            key=t.load_private(c.bounded_read(a.private),t.password())
            raw=sign(a.root,a.version,key)
            c.exclusive_write(a.out,raw)
            print("Manifest signed; verify separately / Manifesto assinado; verifique separadamente")
        else:
            public=t.parse_public(c.bounded_read(a.public))
            result=verify(a.root,read_manifest(a.manifest),public,a.expected,a.minimum)
            print(json.dumps(result))
            return 0 if result["inventory_match"] else 2
        return 0
    except (OSError,ValueError,TypeError,EOFError,RecursionError,t.getpass.GetPassWarning):
        print("Provenance rejected; do not elevate / Procedencia recusada; nao eleve")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
