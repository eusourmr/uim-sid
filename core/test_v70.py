"""Selective lab qualification / Qualificacao de defesa seletiva."""
import unittest
import selective as s

class V70Tests(unittest.TestCase):
    def setUp(self):
        self.tick=100
        self.g=s.Gate(lambda:self.tick)
    def activate(self,ttl=5):
        token=self.g.propose(s.TARGET,ttl)
        self.g.approve(token,True)
        return token
    def test_default_allow(self):
        self.assertEqual(self.g.dispatch(s.TARGET),"allow")
    def test_essential_cannot_be_targeted(self):
        with self.assertRaises(ValueError):self.g.propose(s.ESSENTIAL,5)
    def test_external_target_rejected(self):
        with self.assertRaises(ValueError):self.g.propose("192.0.2.1",5)
    def test_ttl_bounds(self):
        for ttl in (0,31,True,1.5):
            with self.assertRaises(ValueError):self.g.propose(s.TARGET,ttl)
    def test_confirmation_required(self):
        token=self.g.propose(s.TARGET,5)
        with self.assertRaises(ValueError):self.g.approve(token)
        self.assertEqual(self.g.dispatch(s.TARGET),"allow")
    def test_wrong_token(self):
        token=self.g.propose(s.TARGET,5)
        with self.assertRaises(ValueError):self.g.approve("x"*32,True)
        self.assertEqual(self.g.dispatch(s.TARGET),"allow")
    def test_single_use(self):
        token=self.activate()
        with self.assertRaises(ValueError):self.g.approve(token,True)
    def test_approval_expiry(self):
        token=self.g.propose(s.TARGET,5)
        self.tick+=10
        with self.assertRaises(ValueError):self.g.approve(token,True)
    def test_restrict(self):
        self.activate()
        self.assertEqual(self.g.dispatch(s.TARGET),"deny")
    def test_preserve_essential(self):
        self.activate()
        self.assertEqual(self.g.dispatch(s.ESSENTIAL),"allow")
    def test_no_renewal(self):
        self.activate()
        with self.assertRaises(ValueError):self.g.propose(s.TARGET,10)
    def test_rollback(self):
        self.activate()
        self.g.rollback()
        self.assertEqual(self.g.dispatch(s.TARGET),"allow")
        self.assertFalse(self.g.status()["active"])
    def test_expiry(self):
        self.activate()
        self.tick+=5
        self.assertEqual(self.g.dispatch(s.TARGET),"allow")
        self.assertIn("expired",[a["event"] for a in self.g.audit])
    def test_clock_rollback(self):
        self.activate()
        self.tick-=1
        self.assertEqual(self.g.dispatch(s.TARGET),"allow")
        self.assertTrue(self.g.status()["clock_fault"])
        with self.assertRaises(ValueError):self.g.propose(s.TARGET,5)
    def test_invalid_clock(self):
        self.activate()
        self.tick=float("nan")
        self.assertEqual(self.g.dispatch(s.TARGET),"allow")
        self.assertFalse(self.g.status()["active"])
    def test_unknown_lane(self):
        self.assertEqual(self.g.dispatch("unknown"),"invalid")
    def test_bounded_audit(self):
        for _ in range(40):
            self.activate()
            self.g.rollback()
        self.assertEqual(len(self.g.audit),s.AUDIT_LIMIT)
        self.assertNotIn("token",str(self.g.status()))
    def test_context_exit_releases(self):
        with s.Gateway(self.g):
            self.activate()
        self.assertFalse(self.g.status()["active"])
    def test_actual_tcp(self):
        with s.Gateway(self.g) as gw:
            self.assertEqual(gw.probe(s.TARGET),"allow")
            self.activate()
            self.assertEqual(gw.probe(s.TARGET),"deny")
            self.assertEqual(gw.probe(s.ESSENTIAL),"allow")
            self.g.rollback()
            self.assertEqual(gw.probe(s.TARGET),"allow")
    def test_demo(self):
        result=s.demo()
        self.assertTrue(result["real_loopback_tcp"])
        self.assertFalse(result["os_enforcement"])
        self.assertFalse(result["active_after"])
        self.assertEqual(result["after_expiry"],"allow")
