import tempfile
from pathlib import Path
import unittest
import cooperative as c
import trust as t
import pilot
import welcome

class WelcomeTests(unittest.TestCase):
    def test_exit(self):
        self.assertIsNone(welcome.command("0"))
    def test_fixed_commands(self):
        self.assertEqual(welcome.command("3"),["pilot.py","demo"])
        self.assertIsNone(welcome.command("../anything"))
    def test_languages(self):
        self.assertEqual(set(welcome.MENU),{"pt-BR","en"})
    def test_default_loopback(self):
        a=pilot.parser().parse_args(["receive","--directory","x","--peer-cert","y"])
        self.assertEqual(a.host,"127.0.0.1")
        self.assertFalse(a.allow_lan)

@unittest.skipUnless(t.AVAILABLE,"optional cryptography unavailable")
class PilotTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a=t.Ed25519PrivateKey.generate()
        self.b=t.Ed25519PrivateKey.generate()
        self.local=t.public_record(self.b.public_key())["fingerprint"]
        self.peer=t.public_record(self.a.public_key())
        self.store=t.Store(Path(tmp.name)/"test.db",self.local,peer_limit=2,report_limit=2)
        self.addCleanup(self.store.close)
        self.store.enroll(c.canonical(self.peer),self.peer["fingerprint"])
    def report(self):
        return t.sign(self.a,self.local,"auth.failure",100)
    def test_peer_report_cap(self):
        self.assertEqual(self.store.admit(self.report(),101),"accepted")
        self.assertEqual(self.store.admit(self.report(),101),"accepted")
        self.assertEqual(self.store.admit(self.report(),101),"capacity_rejected")
    def test_duplicate_precedes_cap(self):
        raw=self.report()
        self.store.admit(raw,101)
        self.store.admit(self.report(),101)
        self.assertEqual(self.store.admit(raw,101),"duplicate")
    def test_expiry_releases_cap(self):
        self.store.admit(self.report(),101)
        self.store.admit(self.report(),101)
        self.assertEqual(self.store.admit(t.sign(self.a,self.local,"auth.failure",401),401),"accepted")
    def test_revocation(self):
        self.store.admit(self.report(),101)
        self.store.revoke(self.peer["fingerprint"])
        self.assertEqual(self.store.admit(self.report(),101),"revoked")
        self.assertEqual(self.store.status(101)["active_reports"],0)
    def test_enrollment_cap(self):
        p=t.public_record(t.Ed25519PrivateKey.generate().public_key())
        self.store.enroll(c.canonical(p),p["fingerprint"])
        p=t.public_record(t.Ed25519PrivateKey.generate().public_key())
        with self.assertRaises(ValueError):
            self.store.enroll(c.canonical(p),p["fingerprint"])
