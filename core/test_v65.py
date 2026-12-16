"""Resilience regression tests / Testes de resiliencia."""
import io
import json
import tempfile
import unittest
from pathlib import Path
import correlation
import dashboard
import history
import resilience as r

class V65Tests(unittest.TestCase):
    def test_stop_byte(self):
        s=r.Stop(io.BytesIO(b"S"));s.thread.join(1)
        self.assertTrue(s.requested())
    def test_stop_eof(self):
        s=r.Stop(io.BytesIO());s.thread.join(1)
        self.assertTrue(s.requested())
    def test_stale(self):
        self.assertEqual(r.session_state({"lifecycle":"reporting","updated":100,"snapshot":{}},191),"stale")
    def test_future(self):
        self.assertEqual(r.session_state({"lifecycle":"reporting","updated":100,"snapshot":{}},99),"clock_uncertain")
    def test_waiting(self):
        self.assertEqual(r.session_state({"lifecycle":"reporting","updated":100,"snapshot":None},101),"waiting")
    def test_closed(self):
        self.assertEqual(r.session_state({"lifecycle":"ended","updated":100,"snapshot":{}},101),"closed")
    def test_recent(self):
        self.assertEqual(r.session_state({"lifecycle":"reporting","updated":100,"snapshot":{}},101),"recent")
    def test_reason_separation(self):
        v=history.sanitize(correlation.demo())
        self.assertIn("local_signals",r.reasons(v))
        self.assertIn("peer_reports",r.reasons(v))
        self.assertNotIn("Security_gap",r.reasons(v))
    def test_gap_reason(self):
        v=history.sanitize(correlation.Correlator(lambda:100).snapshot())
        self.assertIn("Security_gap",r.reasons(v))
        self.assertIn("network_gap",r.reasons(v))
    def test_inconsistent_coverage(self):
        state=correlation.Correlator(lambda:100).snapshot()
        state["coverage"]=True
        with self.assertRaises(ValueError):history.sanitize(state)
    def test_false_normal(self):
        state=correlation.demo()
        state["aegis"]["level"]="normal"
        with self.assertRaises(ValueError):history.sanitize(state)
    def test_duplicate_history_fields(self):
        with self.assertRaises(ValueError):history.decode('{"level":"normal","level":"investigate"}')
    def test_filter(self):
        events=[{"kind":"started"},{"kind":"state_change"},{"kind":"ended"}]
        self.assertEqual(len(dashboard.filtered(events,"changes")),1)
        self.assertEqual(len(dashboard.filtered(events,"lifecycle")),2)
        self.assertEqual(len(dashboard.filtered(events,"all")),3)
    def test_translation_parity(self):
        self.assertEqual(set(dashboard.WORDS["en"]),set(dashboard.WORDS["pt-BR"]))
    def test_demo(self):
        self.assertTrue(r.demo()["managed_stop"])
