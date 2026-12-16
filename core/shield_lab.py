"""In-memory containment model ONLY / Modelo de contencao SOMENTE em memoria.
Never calls operating-system enforcement APIs / Nunca chama APIs de bloqueio.
"""
import argparse
import ipaddress
import json
import time
import uim

class Lab:
    def __init__(self,clock=time.monotonic):
        self.clock=clock
        self.leases={}
    def expire(self):
        now=self.clock()
        expired=[k for k,v in self.leases.items() if v<=now]
        for k in expired:
            del self.leases[k]
        return expired
    def approve(self,target,ttl,decision,confirmed=False):
        self.expire()
        ip=ipaddress.ip_address(target)
        allowed=any(ip in ipaddress.ip_network(net) for net in ("192.0.2.0/24","198.51.100.0/24","203.0.113.0/24","2001:db8::/32"))
        if not allowed or confirmed is not True or decision!="alert" or type(ttl) is not int or not 1<=ttl<=60 or len(self.leases)>=16:
            raise ValueError("lab only / somente laboratorio")
        target=str(ip)
        if target in self.leases:
            raise ValueError("existing lease / concessao existente")
        self.leases[target]=self.clock()+ttl
        return self.state("simulated_lease")
    def rollback(self,target):
        self.expire()
        self.leases.pop(str(ipaddress.ip_address(target)),None)
        return self.state("simulated_rollback")
    def state(self,code):
        self.expire()
        return {"schema":"uim.shield.lab.v1","version":uim.VERSION,"code":code,"mode":"lab","action":"none","applied":False,"active_simulations":len(self.leases)}

def main():
    p=argparse.ArgumentParser(description="Synthetic lab only / Somente laboratorio sintetico")
    p.add_argument("--demo",action="store_true",required=True)
    p.parse_args()
    lab=Lab()
    for result in (lab.approve("192.0.2.10",30,"alert",confirmed=True),lab.rollback("192.0.2.10")):
        print(json.dumps(result))
if __name__=="__main__":
    main()
