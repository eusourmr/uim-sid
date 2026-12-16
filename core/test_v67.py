"""Release manifest qualification / Qualificacao do manifesto."""
import json
import tempfile
import unittest
from pathlib import Path
import cooperative as c
import trust as t
import provenance as p

@unittest.skipUnless(t.AVAILABLE,"optional cryptography unavailable")
class V67Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        p.fixture(self.root)
        self.key=t.Ed25519PrivateKey.generate()
        self.pub=t.public_record(self.key.public_key())
        self.raw=p.sign(self.root,"0.6.7",self.key)
    def verify(self,raw=None,expected=None,minimum="0.6.7"):
        return p.verify(self.root,self.raw if raw is None else raw,self.pub,self.pub["fingerprint"] if expected is None else expected,minimum)
    def test_valid(self):
        self.assertTrue(self.verify()["inventory_match"])
    def test_modified_file(self):
        (self.root/p.FILES[0]).write_bytes(b"changed")
        self.assertFalse(self.verify()["inventory_match"])
    def test_missing_file(self):
        (self.root/p.FILES[0]).unlink()
        self.assertFalse(self.verify()["inventory_match"])
    def test_wrong_pin(self):
        with self.assertRaises(ValueError):self.verify(expected="0"*64)
    def test_downgrade(self):
        with self.assertRaises(ValueError):self.verify(minimum="0.6.8")
    def test_tampered_manifest(self):
        obj=json.loads(self.raw);obj["manifest"]["version"]="0.6.8"
        with self.assertRaises(ValueError):self.verify(c.canonical(obj))
    def test_wrong_signature(self):
        obj=json.loads(self.raw);obj["signature"]="0"*128
        with self.assertRaises(ValueError):self.verify(c.canonical(obj))
    def test_missing_inventory(self):
        obj=json.loads(self.raw);obj["manifest"]["files"].pop()
        with self.assertRaises(ValueError):self.verify(c.canonical(obj))
    def test_path_traversal(self):
        obj=json.loads(self.raw);obj["manifest"]["files"][0]["path"]="../outside"
        with self.assertRaises(ValueError):self.verify(c.canonical(obj))
    def test_crlf(self):
        (self.root/"core/uim.py").write_bytes(b"fixture\r\n")
        self.assertTrue(self.verify()["inventory_match"])
    def test_binary_exact(self):
        (self.root/"assets/logo.webp").write_bytes(b"fixture\r\n")
        self.assertFalse(self.verify()["inventory_match"])
    def test_no_install_trust(self):
        r=self.verify()
        self.assertFalse(r["installation_trusted"])
        self.assertFalse(r["extra_files_checked"])
    def test_demo(self):
        self.assertTrue(p.demo()["tampering_detected"])
    def test_duplicate_field(self):
        with self.assertRaises(ValueError):p.parse(b'{"manifest":{},"manifest":{},"signature":""}')
