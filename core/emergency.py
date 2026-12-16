"""Emergency policy model; no enforcement / Modelo emergencial sem execucao."""
import argparse
import json

KINDS={"identity","network","integrity","endpoint","data"}
def evaluate(signals,critical=False,coverage=True,authorized=False):
    """Synthetic inputs only; independent provenance must be established outside model."""
    if type(critical) is not bool or type(coverage) is not bool or type(authorized) is not bool:
        raise ValueError("invalid flags / flags invalidas")
    if not isinstance(signals,list) or len(signals)>16:
        raise ValueError("invalid signals / sinais invalidos")
    verified=set()
    suspicious=False
    for item in signals:
        if not isinstance(item,dict) or set(item)!={"kind","verified","severe"} or item["kind"] not in KINDS or type(item["verified"]) is not bool or type(item["severe"]) is not bool:
            raise ValueError("invalid evidence / evidencia invalida")
        suspicious=True
        if item["verified"] and item["severe"]:
            verified.add(item["kind"])
    if len(verified)>=2:
        level="critical_review" if critical or not coverage else "isolation_review"
        proposal="review_scoped_isolation"
    elif suspicious or not coverage:
        level="investigate"
        proposal="preserve_evidence_and_review"
    else:
        level="normal"
        proposal="observe"
    return {"schema":"uim.emergency.lab.v1","mode":"lab","level":level,"proposal":proposal,"distinct_verified_categories":len(verified),"coverage":coverage,"critical_asset":critical,"authorization_recorded":authorized,"action":"none","applied":False,"global_shutdown_allowed":False,"notify":"authorized_incident_team" if level!="normal" else "none"}

def main():
    p=argparse.ArgumentParser(description="Emergency policy simulation / Simulacao de politica emergencial")
    p.add_argument("--demo",action="store_true",required=True)
    p.parse_args()
    one={"kind":"identity","verified":True,"severe":True}
    two={"kind":"data","verified":True,"severe":True}
    for result in (evaluate([]),evaluate([one]),evaluate([one,two]),evaluate([one,two],critical=True)):
        print(json.dumps(result,ensure_ascii=True))
if __name__=="__main__":
    main()
