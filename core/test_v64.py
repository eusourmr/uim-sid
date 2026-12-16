"""Bounded history and read-only dashboard model / Historico e modelo do painel."""
import tempfile
import unittest
from pathlib import Path
import correlation
import history as h

class V64Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"db"
        self.state=correlation.demo()
        self.j=h.Journal(self.path,"observer",100)
        self.addCleanup(self.j.close)
    def test_absent_read(self):
        p=Path(self.tmp.name)/"absent"
        self.assertEqual(h.read(p,101)["storage"],"absent")
        self.assertFalse(p.exists())
    def test_fresh_requires_sample(self):
        self.assertFalse(h.read(self.path,101)["sessions"][0]["fresh_report"])
    def test_record(self):
        self.j.record(self.state,1024,0.1,101)
        row=h.read(self.path,102)["sessions"][0]
        self.assertTrue(row["fresh_report"])
        self.assertEqual(row["snapshot"]["level"],"investigate")
    def test_dedupe(self):
        self.j.record(self.state,1024,0.1,101)
        self.j.record(self.state,2048,0.2,102)
        r=h.read(self.path,102)
        self.assertEqual(sum(x["kind"]=="state_change" for x in r["events"]),1)
        self.assertEqual(r["sessions"][0]["snapshot"]["working_set_bytes"],2048)
    def test_close(self):
        self.j.record(self.state,now=101)
        self.j.finish("ended",102)
        self.assertFalse(h.read(self.path,102)["sessions"][0]["fresh_report"])
    def test_stale(self):
        self.j.record(self.state,now=101)
        self.assertFalse(h.read(self.path,192)["sessions"][0]["fresh_report"])
    def test_future_not_fresh(self):
        self.j.record(self.state,now=105)
        self.assertFalse(h.read(self.path,104)["sessions"][0]["fresh_report"])
    def test_clock_rollback(self):
        self.j.record(self.state,now=105)
        with self.assertRaises(ValueError):
            self.j.record(self.state,now=104)
    def test_no_raw_fields(self):
        state=dict(self.state,source="192.0.2.10",private_key="secret")
        self.j.record(state,now=101)
        text=str(h.read(self.path,101))
        self.assertNotIn("192.0.2.10",text)
        self.assertNotIn("secret",text)
    def test_no_action(self):
        with self.assertRaises(ValueError):
            self.j.record(dict(self.state,applied=True),now=101)
    def test_retention(self):
        self.j.record(self.state,now=101)
        future=102+h.RETENTION
        j=h.Journal(self.path,"broker",future)
        try:
            r=h.read(self.path,future)
            self.assertEqual(len(r["sessions"]),1)
            self.assertEqual(len(r["events"]),1)
        finally:
            j.close()
    def test_event_bound(self):
        for i in range(h.MAX_EVENTS+10):
            state=dict(self.state,local_reported_signals=["audit.clear"] if i%2 else [])
            self.j.record(state,now=101+i)
        self.assertEqual(len(h.read(self.path,101+h.MAX_EVENTS+10)["events"]),h.MAX_EVENTS)
    def test_session_separation(self):
        self.j.record(self.state,now=101)
        b=h.Journal(self.path,"broker",102)
        try:
            b.record(self.state,now=103)
            self.assertEqual(len(h.read(self.path,103)["sessions"]),2)
            self.j.finish("ended",104)
            self.assertEqual(sum(s["fresh_report"] for s in h.read(self.path,104)["sessions"]),1)
        finally:
            b.close()
    def test_demo(self):
        r=h.demo()
        self.assertEqual(r["state_changes"],1)
        self.assertTrue(r["fresh_before"])
        self.assertFalse(r["fresh_after"])
    def test_closed_write_rejected(self):
        self.j.finish("ended",101)
        with self.assertRaises(ValueError):
            self.j.record(self.state,now=102)
    def test_history_failure_isolated(self):
        notices=[]
        r=h.Recorder(self.path/"not-a-dir","observer",lambda:notices.append(True))
        self.assertEqual(notices,[True])
        r.record(self.state)
        r.finish("ended")
