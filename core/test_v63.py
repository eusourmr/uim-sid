"""TLS and bounded exchange tests / Testes TLS e troca limitada."""
import json
import socket
import struct
import tempfile
import time
import unittest
from pathlib import Path
import cooperative as c
import trust as t
import transport as tr
import correlation

class V63CoreTests(unittest.TestCase):
    def test_loopback(self):
        self.assertEqual(tr.address("127.0.0.1"),"127.0.0.1")
    def test_private_opt_in(self):
        with self.assertRaises(ValueError):
            tr.address("192.168.1.10")
        self.assertEqual(tr.address("192.168.1.10",True),"192.168.1.10")
    def test_public_rejected(self):
        for value in ("8.8.8.8","0.0.0.0","::","224.0.0.1","example.com"):
            with self.assertRaises(ValueError):
                tr.address(value,True)
    def test_frame_roundtrip(self):
        x,y=socket.socketpair()
        with x,y:
            tr.frame(x,b"abc",time.monotonic()+2)
            self.assertEqual(tr.read_frame(y,time.monotonic()+2),b"abc")
    def test_large_frame(self):
        x,y=socket.socketpair()
        with x,y:
            x.sendall(struct.pack("!I",tr.MAX_FRAME+1))
            with self.assertRaises(ValueError):
                tr.read_frame(y,time.monotonic()+2)
    def test_truncated(self):
        x,y=socket.socketpair()
        with x,y:
            x.sendall(struct.pack("!I",4)+b"a")
            x.shutdown(socket.SHUT_WR)
            with self.assertRaises(EOFError):
                tr.read_frame(y,time.monotonic()+2)
    def test_empty_frame(self):
        x,y=socket.socketpair()
        with x,y:
            with self.assertRaises(ValueError):
                tr.frame(x,b"",time.monotonic()+2)
    def test_signed_context_not_verified_fact(self):
        co=correlation.Correlator(lambda:100)
        r=co.snapshot({"schema":"uim.cooperative.status.v1","trust_model":"ed25519_explicit_pinning","categories":[{"kind":"auth.failure","reports":1}]})
        self.assertEqual(r["peer_trust_model"],"ed25519_explicit_pinning")
        self.assertEqual(r["aegis"]["distinct_verified_categories"],0)
        self.assertFalse(r["applied"])

@unittest.skipUnless(t.AVAILABLE,"optional cryptography unavailable")
class V63TrustTests(unittest.TestCase):
    def test_certificate_identity(self):
        key=t.Ed25519PrivateKey.generate()
        p,der=tr.cert_record(tr.certificate(key))
        self.assertEqual(p,t.public_record(key.public_key()))
        self.assertTrue(der)
    def test_multiple_certificates(self):
        key=t.Ed25519PrivateKey.generate()
        cert=tr.certificate(key)
        with self.assertRaises(ValueError):
            tr.cert_record(cert+cert)
    def test_untrusted_peer(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=t.Ed25519PrivateKey.generate()
            b=t.Ed25519PrivateKey.generate()
            s=t.Store(Path(tmp)/"db",t.public_record(a.public_key())["fingerprint"])
            try:
                with self.assertRaises(ValueError):
                    tr.active_peer(s,t.public_record(b.public_key()))
            finally:
                s.close()
    def test_revoked_peer(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=t.Ed25519PrivateKey.generate()
            b=t.Ed25519PrivateKey.generate()
            p=t.public_record(b.public_key())
            s=t.Store(Path(tmp)/"db",t.public_record(a.public_key())["fingerprint"])
            try:
                s.enroll(c.canonical(p),p["fingerprint"])
                s.revoke(p["fingerprint"])
                with self.assertRaises(ValueError):
                    tr.active_peer(s,p)
            finally:
                s.close()
    def test_exact_pin(self):
        class Fake:
            def version(self): return "TLSv1.3"
            def getpeercert(self,binary_form): return b"other"
        with self.assertRaises(ValueError):
            tr.checked(Fake(),b"expected")
    def test_real_loopback_exchange(self):
        r=tr.demo()
        self.assertTrue(r["client"]["mutual_certificate_verified"])
        self.assertEqual(r["client"]["results"],r["server"]["results"])
        self.assertEqual(r["client"]["results"][0]["result"],"accepted")
        self.assertEqual(r["memory"]["active_reports"],1)
        self.assertFalse(r["memory"]["applied"])
