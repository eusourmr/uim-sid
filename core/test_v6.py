"""Cooperative evidence and authenticated closure tests / Testes cooperativos."""
import json
import socket
import tempfile
import unittest
from pathlib import Path
import broker
import cooperative as c

class V6Tests(unittest.TestCase):
    def setUp(self):
        self.a,self.b=c.make_pair("a","b")
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"memory.db"
        self.store=c.Memory(self.path,"b",limit=2)
        self.addCleanup(self.store.close)
    def test_pair(self):
        self.assertEqual(c.config(c.canonical(self.a)),self.a)
    def test_authenticated(self):
        raw=c.export(self.a,"auth.failure",100)
        self.assertEqual(c.verify(self.b,raw,101)["sender"],"a")
    def test_tampered(self):
        obj=json.loads(c.export(self.a,"auth.failure",100))
        obj["payload"]["kind"]="audit.clear"
        with self.assertRaises(ValueError):
            c.verify(self.b,c.canonical(obj),101)
    def test_wrong_recipient(self):
        with self.assertRaises(ValueError):
            c.verify(self.a,c.export(self.a,"auth.failure",100),101)
    def test_wrong_key(self):
        other=dict(self.b,key="0"*64)
        with self.assertRaises(ValueError):
            c.verify(other,c.export(self.a,"auth.failure",100),101)
    def test_expiry(self):
        with self.assertRaises(ValueError):
            c.verify(self.b,c.export(self.a,"auth.failure",100,10),110)
    def test_future(self):
        with self.assertRaises(ValueError):
            c.verify(self.b,c.export(self.a,"auth.failure",200),100)
    def test_duplicate(self):
        raw=c.export(self.a,"auth.failure",100)
        self.assertEqual(self.store.admit(self.b,raw,101),"accepted")
        self.assertEqual(self.store.admit(self.b,raw,102),"duplicate")
    def test_persistent(self):
        raw=c.export(self.a,"audit.clear",100)
        self.store.admit(self.b,raw,101)
        other=c.Memory(self.path,"b")
        try:
            self.assertEqual(other.admit(self.b,raw,102),"duplicate")
        finally:
            other.close()
    def test_capacity(self):
        for _ in range(2):
            self.assertEqual(self.store.admit(self.b,c.export(self.a,"auth.failure",100),101),"accepted")
        self.assertEqual(self.store.admit(self.b,c.export(self.a,"audit.clear",100),101),"capacity_rejected")
    def test_purge_and_clock(self):
        raw=c.export(self.a,"auth.failure",100,10)
        self.store.admit(self.b,raw,101)
        self.assertEqual(self.store.status(110)["active_reports"],0)
        with self.assertRaises(ValueError):
            self.store.admit(self.b,raw,105)
    def test_no_action(self):
        self.store.admit(self.b,c.export(self.a,"auth.failure",100),101)
        result=self.store.status(101)
        self.assertFalse(result["independent_corroboration_verified"])
        self.assertEqual(result["action"],"none")
    def test_control_roundtrip(self):
        x,y=socket.socketpair()
        with x,y:
            x.sendall(broker.control(b"k"*32,0,b"S"))
            self.assertEqual(broker.read_control(y,b"k"*32,0,(b"S",)),b"S")
    def test_control_replay(self):
        x,y=socket.socketpair()
        with x,y:
            x.sendall(broker.control(b"k"*32,0,b"A"))
            with self.assertRaises(ValueError):
                broker.read_control(y,b"k"*32,1,(b"A",))
    def test_control_wrong_role(self):
        x,y=socket.socketpair()
        with x,y:
            x.sendall(broker.control(b"k"*32,0,b"C"))
            with self.assertRaises(ValueError):
                broker.read_control(y,b"k"*32,0,(b"A",b"S"))
    def test_control_tamper(self):
        x,y=socket.socketpair()
        with x,y:
            raw=bytearray(broker.control(b"k"*32,0,b"S"))
            raw[-1]^=1
            x.sendall(raw)
            with self.assertRaises(ValueError):
                broker.read_control(y,b"k"*32,0,(b"S",))
    def test_file_bound(self):
        with self.assertRaises(ValueError):
            c.strict_json(b"x"*(c.MAX_FILE+1))
    def test_duplicate_json_keys(self):
        with self.assertRaises(ValueError):
            c.strict_json(b'{"a":1,"a":2}')
    def test_demo(self):
        r=c.demo()
        self.assertEqual((r["first"],r["repeat"]),("accepted","duplicate"))
    def test_command_rejected(self):
        obj=json.loads(c.export(self.a,"auth.failure",100))
        obj["payload"]["command"]="block"
        obj["tag"]=c.auth(self.a["key"],obj["payload"])
        with self.assertRaises(ValueError):
            c.verify(self.b,c.canonical(obj),101)
