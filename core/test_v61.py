"""Integration and trust boundary tests / Testes de integracao e confianca."""
import tempfile
import unittest
from pathlib import Path
import correlation as c
import cooperative as p
import uim

PROFILE={"established_tcp":8,"process_count":3,"largest_process_connections":4}
WARM={"deviation":"warming_up","warmup":True}
ABOVE={"deviation":"above_range","warmup":False}

class V61Tests(unittest.TestCase):
    def setUp(self):
        self.now=100
        self.cor=c.Correlator(lambda:self.now)
        self.core=uim.Core(clock=lambda:self.now)
    def event(self,kind,**fields):
        self.cor.decision(self.core.evaluate(dict(schema="uim.event.v1",type=kind,**fields)))
    def ready(self):
        for channel in ("Security","System"):
            self.event("sensor.status",channel=channel,status="ready")
        self.cor.network(PROFILE,WARM)
    def test_unknown(self):
        self.assertEqual(self.cor.snapshot()["aegis"]["level"],"investigate")
    def test_normal(self):
        self.ready()
        self.assertEqual(self.cor.snapshot()["aegis"]["level"],"normal")
    def test_gap(self):
        self.ready()
        self.event("sensor.status",channel="Security",status="gap")
        self.assertFalse(self.cor.snapshot()["coverage"])
    def test_recovered(self):
        self.ready()
        self.event("sensor.status",channel="Security",status="gap")
        self.event("sensor.status",channel="Security",status="recovered")
        self.assertTrue(self.cor.snapshot()["coverage"])
    def test_expiry(self):
        self.ready()
        self.event("audit.clear",event_id=1102)
        self.now=220
        self.assertEqual(self.cor.snapshot()["local_reported_signals"],[])
    def test_single_network_deviation(self):
        self.ready()
        self.cor.network(PROFILE,ABOVE)
        self.assertEqual(self.cor.snapshot()["local_reported_signals"],[])
    def test_two_network_deviations(self):
        self.ready()
        self.cor.network(PROFILE,ABOVE)
        self.cor.network(PROFILE,ABOVE)
        self.assertIn("tcp.deviation",self.cor.snapshot()["local_reported_signals"])
    def test_network_gap(self):
        self.ready()
        self.cor.network(None,{})
        self.assertFalse(self.cor.snapshot()["coverage"])
    def test_no_pid(self):
        self.ready()
        self.assertEqual(self.cor.snapshot()["network"],PROFILE)
    def test_invalid_profile(self):
        with self.assertRaises(ValueError):
            self.cor.network(dict(PROFILE,pid=7),WARM)
    def test_overlap_no_independence(self):
        self.ready()
        self.event("audit.clear",event_id=1102)
        result=self.cor.snapshot({"schema":"uim.cooperative.status.v1","categories":[{"kind":"audit.clear","reports":2}]})
        self.assertEqual(result["category_overlap"],["audit.clear"])
        self.assertFalse(result["independent_corroboration_verified"])
        self.assertEqual(result["aegis"]["level"],"investigate")
        self.assertFalse(result["applied"])
    def test_remote_only(self):
        self.ready()
        result=self.cor.snapshot({"schema":"uim.cooperative.status.v1","categories":[{"kind":"auth.failure","reports":3}]})
        self.assertEqual(result["local_reported_signals"],[])
        self.assertEqual(result["aegis"]["level"],"investigate")
    def test_peer_failure(self):
        self.ready()
        result=self.cor.snapshot({"schema":"uim.cooperative.unavailable.v1"})
        self.assertEqual(result["peer_state"],"unavailable")
        self.assertEqual(result["aegis"]["level"],"investigate")
    def test_dedupe_notice(self):
        self.ready()
        self.assertTrue(self.cor.snapshot()["state_changed"])
        self.assertFalse(self.cor.snapshot()["state_changed"])
    def test_clock_rollback(self):
        self.ready()
        self.now=99
        with self.assertRaises(ValueError):
            self.cor.snapshot()
    def test_revocation(self):
        a,b=p.make_pair("a","b")
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"memory.db"
            m=p.Memory(path,"b")
            try:
                self.assertEqual(m.admit(b,p.export(a,"audit.clear",100),101),"accepted")
                m.revoke("a")
                self.assertEqual(m.status(101)["active_reports"],0)
            finally:
                m.close()
            m=p.Memory(path,"b")
            try:
                self.assertEqual(m.admit(b,p.export(a,"auth.failure",102),103),"revoked")
                self.assertEqual(m.status(103)["revoked_peers"],1)
            finally:
                m.close()
    def test_revoke_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            m=p.Memory(Path(tmp)/"memory.db","b")
            try:
                with self.assertRaises(ValueError):
                    m.revoke("b")
            finally:
                m.close()
    def test_demo(self):
        self.assertEqual(c.demo()["aegis"]["level"],"investigate")
