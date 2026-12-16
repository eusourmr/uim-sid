"""Native adapter contract tests / Testes do contrato nativo."""
import unittest
import windows_native as n
import observer as o
import uim

def xml(channel="Security", provider="Microsoft-Windows-Security-Auditing", eid=4625):
    return f'<Event xmlns="http://schemas.microsoft.com/win/2004/08/events/event"><System><Provider Name="{provider}"/><EventID>{eid}</EventID><EventRecordID>10</EventRecordID><Channel>{channel}</Channel></System><EventData><Data Name="IpAddress">192.0.2.1</Data><Data Name="TargetUserName">private-user</Data></EventData></Event>'

class Fake:
    def __init__(self):
        self.rows={c:[] for c in n.IDS}
        self.failed=set()
    def read(self,channel,query="*",limit=1,newest=False):
        if channel in self.failed:
            raise OSError("denied")
        rows=self.rows[channel]
        if query=="*":
            return (rows[-1:] if newest else rows[:1])
        import re
        low,high=map(int,re.findall(r"EventRecordID [<>]=? (\d+)",query))
        return [r for r in rows if low<r[0]<=high][:limit]

class NativeTests(unittest.TestCase):
    def test_parse_minimal(self):
        rid,item=n.parse_xml(xml(),"Security")
        self.assertEqual(rid,10)
        self.assertEqual(item["source"],"192.0.2.1")
        self.assertNotIn("private-user",str(item))
    def test_provider(self):
        self.assertIsNone(n.parse_xml(xml(provider="Unknown"),"Security")[1])
    def test_channel(self):
        with self.assertRaises(ValueError):
            n.parse_xml(xml(),"System")
    def test_no_replay_and_new(self):
        fake=Fake()
        fake.rows["Security"]=[(1,n.event("auth.failure",source="192.0.2.1"))]
        sensor=n.Sensor(fake)
        self.assertEqual(len(sensor.poll()),2)
        fake.rows["Security"].append((2,n.event("auth.failure",source="192.0.2.1")))
        self.assertEqual(sensor.poll()[0]["type"],"auth.failure")
        self.assertEqual(sensor.poll(),[])
    def test_unavailable_recovery(self):
        fake=Fake()
        fake.failed.add("Security")
        sensor=n.Sensor(fake)
        self.assertIn("unavailable",[x["status"] for x in sensor.poll()])
        fake.failed.clear()
        self.assertIn("recovered",[x["status"] for x in sensor.poll()])
    def test_gap(self):
        fake=Fake()
        fake.rows["System"]=[(10,None)]
        sensor=n.Sensor(fake)
        sensor.poll()
        fake.rows["System"]=[(30,None)]
        self.assertIn("gap",[x["status"] for x in sensor.poll()])
    def test_baseline(self):
        b=o.Baseline()
        for i in range(40):
            b.observe(i)
        result=b.observe(100)
        self.assertEqual(result["samples"],30)
        self.assertEqual(result["minimum"],10)
        self.assertEqual(result["maximum"],39)
        self.assertFalse(result["warmup"])
    def test_invalid_sample(self):
        with self.assertRaises(ValueError):
            o.Baseline().observe(True)
    def test_observation_only(self):
        self.assertEqual(o.output("x","en","pt")["action"],"none")
        self.assertFalse(uim.simulate(uim.Core().evaluate({}))["simulation"]["applied"])

if __name__=="__main__":
    unittest.main()
