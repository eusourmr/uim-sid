"""Operational hardening and emergency model tests."""
import unittest
import session_pair as p
import emergency as e

class V51Tests(unittest.TestCase):
    def test_pair_roundtrip(self):
        key=b"x"*32
        self.assertEqual(p.unpack(p.pack(key,48157,100),48157,101),key)
    def test_expired(self):
        with self.assertRaises(ValueError):
            p.unpack(p.pack(b"x"*32,48157,100),48157,220)
    def test_wrong_port(self):
        with self.assertRaises(ValueError):
            p.unpack(p.pack(b"x"*32,48157,100),48158,101)
    def test_gap(self):
        self.assertEqual(e.evaluate([],coverage=False)["level"],"investigate")
    def test_duplicate_category(self):
        signal={"kind":"identity","verified":True,"severe":True}
        self.assertEqual(e.evaluate([signal,signal])["level"],"investigate")
    def test_unverified(self):
        signal={"kind":"data","verified":False,"severe":True}
        self.assertEqual(e.evaluate([signal])["distinct_verified_categories"],0)
    def test_correlated(self):
        signals=[{"kind":k,"verified":True,"severe":True} for k in ("identity","data")]
        r=e.evaluate(signals)
        self.assertEqual(r["level"],"isolation_review")
        self.assertFalse(r["applied"])
    def test_critical(self):
        signals=[{"kind":k,"verified":True,"severe":True} for k in ("identity","data")]
        r=e.evaluate(signals,critical=True,authorized=True)
        self.assertEqual(r["level"],"critical_review")
        self.assertFalse(r["global_shutdown_allowed"])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            e.evaluate([{"kind":"identity","verified":1,"severe":True}])
