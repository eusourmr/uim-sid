"""Persistent outbox regression tests / Testes de fila persistente."""
import json
import tempfile
import unittest
from pathlib import Path
import cooperative as c
import trust as t
import outbox as o

@unittest.skipUnless(t.AVAILABLE,"optional cryptography unavailable")
class V66Tests(unittest.TestCase):
    def setUp(self):
        self.a=t.Ed25519PrivateKey.generate();self.b=t.Ed25519PrivateKey.generate()
        self.ap=t.public_record(self.a.public_key());self.bp=t.public_record(self.b.public_key())["fingerprint"]
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"q.db"
        self.q=o.Outbox(self.path,self.ap);self.addCleanup(self.q.close)
    def raw(self,ttl=600):
        return t.sign(self.a,self.bp,"auth.failure",100,ttl)
    def queued(self):
        raw=self.raw();self.q.add(raw,self.bp,101);return raw
    def receipt(self,rows,result="accepted"):
        return {"tls":"TLSv1.3","mutual_certificate_verified":True,"results":[{"id":x[0],"result":result} for x in rows]}
    def test_duplicate(self):
        raw=self.queued();self.assertEqual(self.q.add(raw,self.bp,102),"duplicate")
    def test_expiry(self):
        self.q.add(self.raw(10),self.bp,101);self.assertEqual(self.q.status(110)["queued"],0)
    def test_capacity(self):
        for _ in range(o.LIMIT):self.q.add(self.raw(),self.bp,101)
        self.assertEqual(self.q.add(self.raw(),self.bp,101),"capacity_rejected")
    def test_batch(self):
        for _ in range(10):self.q.add(self.raw(),self.bp,101)
        self.assertEqual(len(self.q.claim(self.bp,101)),8)
    def test_peer_scope(self):
        self.queued();self.assertEqual(self.q.claim("0"*64,101),[])
    def test_tamper(self):
        data=json.loads(self.raw());data["payload"]["kind"]="audit.clear"
        with self.assertRaises(ValueError):self.q.add(c.canonical(data),self.bp,101)
    def test_restart(self):
        raw=self.queued();self.q.claim(self.bp,101)
        other=o.Outbox(self.path,self.ap)
        try:
            self.assertEqual(other.claim(self.bp,102),[])
            self.assertEqual(other.claim(self.bp,141)[0][1],raw)
        finally:other.close()
    def test_receipt(self):
        self.queued();rows=self.q.claim(self.bp,101);self.q.complete(self.bp,rows,self.receipt(rows),102)
        self.assertEqual(self.q.status(102)["queued"],0)
    def test_duplicate_receipt(self):
        self.queued();rows=self.q.claim(self.bp,101);self.q.complete(self.bp,rows,self.receipt(rows,"duplicate"),102)
        self.assertEqual(self.q.status(102)["queued"],0)
    def test_capacity_receipt(self):
        self.queued();rows=self.q.claim(self.bp,101);self.q.complete(self.bp,rows,self.receipt(rows,"capacity_rejected"),102)
        self.assertEqual(self.q.status(102)["waiting"],1)
    def test_bad_receipt(self):
        self.queued();rows=self.q.claim(self.bp,101);receipt=self.receipt(rows);receipt["results"][0]["id"]="0"*32
        with self.assertRaises(ValueError):self.q.complete(self.bp,rows,receipt,102)
        self.assertEqual(self.q.status(102)["queued"],1)
    def test_retry_limit(self):
        self.queued()
        for now in (101,141,181,241,361):self.assertEqual(len(self.q.claim(self.bp,now)),1)
        self.assertEqual(self.q.claim(self.bp,601),[])
        self.assertEqual(self.q.status(601)["exhausted"],1)
    def test_clock_rollback(self):
        self.q.status(102)
        with self.assertRaises(ValueError):self.q.status(101)
    def test_demo(self):
        self.assertTrue(o.demo()["same_envelope"])
