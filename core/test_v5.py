"""Synthetic 0.5 tests / Testes sinteticos 0.5."""
import socket
import threading
import unittest
import broker as b
import shield_lab as s
import observer as o
import windows_native as n

KEY=b"x"*32
HEART=[n.event("sensor.heartbeat")]
class V5Tests(unittest.TestCase):
    def test_frame_roundtrip(self):
        self.assertEqual(b.decode(KEY,0,b.encode(KEY,0,HEART)[4:]),HEART)
    def test_replay(self):
        with self.assertRaises(ValueError):
            b.decode(KEY,1,b.encode(KEY,0,HEART)[4:])
    def test_tamper(self):
        body=bytearray(b.encode(KEY,0,HEART)[4:])
        body[-1]^=1
        with self.assertRaises(ValueError):
            b.decode(KEY,0,bytes(body))
    def test_wrong_key(self):
        with self.assertRaises(ValueError):
            b.decode(b"y"*32,0,b.encode(KEY,0,HEART)[4:])
    def test_disallowed_event(self):
        with self.assertRaises(ValueError):
            b.encode(KEY,0,[n.event("service.change",event_id=7045)]+HEART)
    def test_batch_limit(self):
        with self.assertRaises(ValueError):
            b.encode(KEY,0,HEART*133)
    def test_no_heartbeat(self):
        with self.assertRaises(ValueError):
            b.encode(KEY,0,[n.event("sensor.status",channel="Security",status="ready")])
    def test_handshake_and_socket(self):
        left,right=socket.socketpair()
        errors=[]
        def server():
            try:
                key=b.handshake(left,KEY,True)
                self.assertEqual(b.recv_batch(left,key,0),HEART)
            except Exception as e:
                errors.append(e)
        t=threading.Thread(target=server,daemon=True)
        with left,right:
            t.start()
            key=b.handshake(right,KEY,False)
            right.sendall(b.encode(key,0,HEART))
            t.join(3)
            self.assertFalse(t.is_alive())
            self.assertEqual(errors,[])
    def test_lab_rollback(self):
        lab=s.Lab()
        self.assertEqual(lab.approve("192.0.2.10",30,"alert",True)["active_simulations"],1)
        self.assertEqual(lab.rollback("192.0.2.10")["active_simulations"],0)
    def test_lab_expiry(self):
        now=[0]
        lab=s.Lab(lambda:now[0])
        lab.approve("192.0.2.10",10,"alert",True)
        now[0]=10
        self.assertEqual(lab.state("test")["active_simulations"],0)
    def test_lab_reject(self):
        lab=s.Lab()
        for target,ttl,decision,confirmed in (("8.8.8.8",30,"alert",True),("192.0.2.1",61,"alert",True),("192.0.2.1",30,"alert",False),("192.0.2.1",30,"observe",True)):
            with self.assertRaises(ValueError):
                lab.approve(target,ttl,decision,confirmed)
    def test_deviation(self):
        base=o.Baseline()
        for _ in range(12):
            base.observe(10)
        self.assertEqual(base.observe(11)["deviation"],"above_range")
    def test_security_only(self):
        class Fake:
            def read(self,channel,**kwargs):
                if channel!="Security":
                    raise AssertionError("wrong channel")
                return []
        self.assertEqual(n.Sensor(Fake(),("Security",)).poll()[0]["channel"],"Security")
    def test_frame_bound(self):
        with self.assertRaises(ValueError):
            b.decode(KEY,0,b"x"*(b.MAX_FRAME+1))
