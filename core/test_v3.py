"""v0.3 tests / testes v0.3."""
import json
import tempfile
import unittest
from pathlib import Path
import uim

class Version3Tests(unittest.TestCase):
    def test_changes(self):
        for kind, eid in [("service.change",7045),("service.change",7040),("firewall.change",4946),("firewall.change",4947),("firewall.change",4948),("audit.clear",1102)]:
            d=uim.Core().evaluate({"schema":"uim.event.v1","type":kind,"event_id":eid})
            self.assertEqual((d["code"],d["action"]),("change","none"))
    def test_bad_change(self):
        d=uim.Core().evaluate({"schema":"uim.event.v1","type":"firewall.change","event_id":7045})
        self.assertEqual(d["code"],"uncertain")
    def test_status(self):
        core=uim.Core()
        for s in ("ready","unavailable","gap","recovered"):
            d=core.evaluate({"schema":"uim.event.v1","type":"sensor.status","channel":"Security","status":s})
            self.assertEqual(d["code"],"coverage")
        self.assertEqual(core.evaluate({"schema":"uim.event.v1","type":"sensor.heartbeat"})["code"],"health")
    def test_missing_ip(self):
        d=uim.Core().evaluate({"schema":"uim.event.v1","type":"auth.failure","source":"-"})
        self.assertEqual((d["code"],d["event_type"]),("uncertain","auth.failure"))
    def test_simulation_never_applies(self):
        c=uim.Core()
        for i in range(5):
            d=uim.simulate(c.evaluate({"schema":"uim.event.v1","type":"auth.failure","source":"192.0.2.10"}))
        self.assertEqual(d["simulation"]["proposed"],"review_temporary_restriction")
        self.assertFalse(d["simulation"]["applied"])
        self.assertEqual(d["action"],"none")
    def test_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"policy.json"
            policy={"schema":"uim.policy.v1","threshold":3,"window":60,"max_sources":16}
            p.write_text(json.dumps(policy),encoding="utf-8")
            c=uim.Core(**uim.load_policy(p))
            for _ in range(3):
                d=c.evaluate({"schema":"uim.event.v1","type":"auth.failure","source":"192.0.2.1"})
            self.assertEqual(d["code"],"alert")
            for value in (True,0,21,"5"):
                policy["threshold"]=value
                p.write_text(json.dumps(policy),encoding="utf-8")
                with self.assertRaises(ValueError): uim.load_policy(p)
            p.write_bytes(b"x"*4097)
            with self.assertRaises(ValueError): uim.load_policy(p)
    def test_hostile_type(self):
        self.assertEqual(uim.Core().evaluate({"schema":"uim.event.v1","type":[]})["code"],"uncertain")
