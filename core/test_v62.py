"""Signed evidence qualification / Qualificacao de evidencia assinada."""
import json
import tempfile
import unittest
from pathlib import Path
import cooperative as c
import trust as t

@unittest.skipUnless(t.AVAILABLE,"optional cryptography unavailable")
class V62Tests(unittest.TestCase):
    def setUp(self):
        self.a=t.Ed25519PrivateKey.generate()
        self.b=t.Ed25519PrivateKey.generate()
        self.ap=t.public_record(self.a.public_key())
        self.bp=t.public_record(self.b.public_key())
        self.fp=self.ap["fingerprint"]
        self.local=self.bp["fingerprint"]
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"trust.db"
        self.store=t.Store(self.path,self.local)
        self.addCleanup(self.store.close)
    def enroll(self):
        return self.store.enroll(c.canonical(self.ap),self.fp)
    def raw(self,now=100,ttl=300):
        return t.sign(self.a,self.local,"auth.failure",now,ttl)
    def test_public(self):
        self.assertEqual(t.parse_public(c.canonical(self.ap)),self.ap)
    def test_unknown(self):
        self.assertEqual(self.store.admit(self.raw(),101),"unknown_peer")
    def test_wrong_pin(self):
        with self.assertRaises(ValueError):
            self.store.enroll(c.canonical(self.ap),"0"*64)
    def test_pin(self):
        self.assertEqual(self.enroll(),"trusted")
        self.assertEqual(self.enroll(),"already_trusted")
    def test_accept(self):
        self.enroll()
        self.assertEqual(self.store.admit(self.raw(),101),"accepted")
    def test_duplicate(self):
        self.enroll()
        raw=self.raw()
        self.store.admit(raw,101)
        self.assertEqual(self.store.admit(raw,102),"duplicate")
    def test_tamper(self):
        self.enroll()
        obj=json.loads(self.raw())
        obj["payload"]["kind"]="audit.clear"
        with self.assertRaises(ValueError):
            self.store.admit(c.canonical(obj),101)
    def test_forgery(self):
        self.enroll()
        obj=json.loads(self.raw())
        obj["signature"]=self.b.sign(t.DOMAIN+c.canonical(obj["payload"])).hex()
        with self.assertRaises(ValueError):
            self.store.admit(c.canonical(obj),101)
    def test_wrong_recipient(self):
        self.enroll()
        raw=t.sign(self.a,"0"*64,"auth.failure",100)
        with self.assertRaises(ValueError):
            self.store.admit(raw,101)
    def test_expired(self):
        self.enroll()
        with self.assertRaises(ValueError):
            self.store.admit(self.raw(ttl=10),110)
    def test_future(self):
        with self.assertRaises(ValueError):
            self.store.admit(self.raw(now=200),100)
    def test_revoke(self):
        self.enroll()
        raw=self.raw()
        self.store.admit(raw,101)
        self.store.revoke(self.fp)
        self.assertEqual(self.store.status(102)["active_reports"],0)
        self.assertEqual(self.store.admit(raw,102),"revoked")
        with self.assertRaises(ValueError):
            self.enroll()
    def test_persistence(self):
        self.enroll()
        self.store.revoke(self.fp)
        s=t.Store(self.path,self.local)
        try:
            self.assertEqual(s.admit(self.raw(),101),"revoked")
        finally:
            s.close()
    def test_no_downgrade(self):
        a,b=c.make_pair("a","b")
        with self.assertRaises(ValueError):
            self.store.admit(c.export(a,"auth.failure",100),101)
    def test_command_reject(self):
        self.enroll()
        obj=json.loads(self.raw())
        obj["payload"]["command"]="block"
        obj["signature"]=self.a.sign(t.DOMAIN+c.canonical(obj["payload"])).hex()
        with self.assertRaises(ValueError):
            self.store.admit(c.canonical(obj),101)
    def test_private_encrypted(self):
        d=Path(self.tmp.name)/"identity"
        pw=b"laboratory-only-password"
        fp=t.key_generate(d,pw)
        self.assertEqual(fp,t.parse_public(c.bounded_read(d/"identity.public.json"))["fingerprint"])
        key=t.load_private(c.bounded_read(d/"identity.private.pem"),pw)
        self.assertEqual(t.public_record(key.public_key())["fingerprint"],fp)
        with self.assertRaises(ValueError):
            t.load_private(c.bounded_read(d/"identity.private.pem"),b"wrong")
    def test_clock(self):
        self.store.status(120)
        with self.assertRaises(ValueError):
            self.store.status(119)
    def test_no_independence(self):
        self.enroll()
        self.store.admit(self.raw(),101)
        status=self.store.status(101)
        self.assertFalse(status["independent_corroboration_verified"])
        self.assertFalse(status["applied"])
    def test_demo(self):
        result=t.demo()
        self.assertEqual((result["unknown"],result["first"],result["repeat"],result["after_revocation"]),("unknown_peer","accepted","duplicate","revoked"))
