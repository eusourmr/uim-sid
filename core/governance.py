"""Reference governance policy / Politica de governanca de referencia.
Review eligibility only, never enforcement or verified authority.
"""
from pathlib import Path
import re

FLAGS=("coverage","evidence","authorization","recovery","proportional","critical","budget_available")
FIELDS={"target","origin","ttl_seconds",*FLAGS}
TARGETS=("lab.workload","lab.essential","external")
ORIGINS=("local","peer")

def evaluate(r):
    if not isinstance(r,dict) or set(r)!=FIELDS or r["target"] not in TARGETS or r["origin"] not in ORIGINS or any(type(r[k]) is not bool for k in FLAGS) or type(r["ttl_seconds"]) is not int or not 0<=r["ttl_seconds"]<=65535:
        raise ValueError("invalid request / solicitacao invalida")
    mask=0
    for key,bit in zip(FLAGS[:5],(1,2,4,8,16)):
        if not r[key]:mask|=bit
    if r["target"]!="lab.workload":mask|=32
    if r["origin"]!="local":mask|=64
    if not 1<=r["ttl_seconds"]<=30:mask|=128
    if r["critical"]:mask|=256
    if not r["budget_available"]:mask|=512
    return {"outcome":"reject" if mask else "review_eligible","reasons":mask,"action":"none","applied":False}

def number(s):
    if not re.fullmatch(r"(0|[1-9][0-9]{0,4})",s,re.ASCII) or int(s)>65535:
        raise ValueError("invalid number / numero invalido")
    return int(s)

def vectors():
    path=Path(__file__).resolve().parent.parent/"conformance/governance.tsv"
    with path.open("r",encoding="ascii") as stream:
        raw=stream.read(16385)
    if len(raw)>16384:raise ValueError("fixture limit / limite de vetores")
    count=0
    for line in raw.splitlines():
        if not line or line.startswith("#"):continue
        a=line.split("\t")
        if len(a)!=12 or not re.fullmatch(r"[A-Za-z0-9_]{1,64}",a[0],re.ASCII) or any(v not in ("0","1") for v in a[3:10]):
            raise ValueError("invalid vector / vetor invalido")
        count+=1
        if count>128:raise ValueError("vector limit / limite de vetores")
        yield a[0],dict(target=a[1],origin=a[2],ttl_seconds=number(a[10]),**dict(zip(FLAGS,(v=="1" for v in a[3:10])))),number(a[11])

def conformance():
    rows=[]
    for name,r,expected in vectors():
        d=evaluate(r)
        if d["reasons"]!=expected or d["applied"]:
            raise ValueError("conformance failure / falha de conformidade")
        rows.append(f'{name}\t{d["outcome"]}\t{d["reasons"]}')
    if not rows:raise ValueError("no vectors / sem vetores")
    return rows

def demo():
    rows=conformance()
    return {"reference":"python","vectors_passed":len(rows),"eligible":sum("\treview_eligible\t" in s for s in rows),"rust_compiled":False,"action":"none","applied":False,"synthetic":True}
