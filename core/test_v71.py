"""Governance reference qualification / Qualificacao da governanca."""
import unittest
import governance as g

class V71Tests(unittest.TestCase):
    def setUp(self):
        self.ok=next(g.vectors())[1]
    def test_vectors(self):
        self.assertEqual(len(g.conformance()),18)
    def test_eligible_not_action(self):
        self.assertEqual(g.evaluate(self.ok),{"outcome":"review_eligible","reasons":0,"action":"none","applied":False})
    def test_strict_boolean(self):
        with self.assertRaises(ValueError):g.evaluate(dict(self.ok,coverage=1))
    def test_unknown_target(self):
        with self.assertRaises(ValueError):g.evaluate(dict(self.ok,target="arbitrary"))
    def test_unknown_field(self):
        with self.assertRaises(ValueError):g.evaluate(dict(self.ok,command="block"))
    def test_bad_duration(self):
        for value in (-1,65536,True,1.5):
            with self.assertRaises(ValueError):g.evaluate(dict(self.ok,ttl_seconds=value))
    def test_peer_not_eligible(self):
        self.assertEqual(g.evaluate(dict(self.ok,origin="peer"))["reasons"],64)
    def test_demo(self):
        self.assertEqual(g.demo()["eligible"],3)
