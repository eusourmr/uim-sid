import json
import unittest
import interop as i

def j(rows):
    return "\n".join(json.dumps(r) for r in rows).encode()

def record(n=1, boot="a"*32):
    return {"_BOOT_ID":boot,"__CURSOR":str(n),"__MONOTONIC_TIMESTAMP":str(n*1000000),
            "_COMM":"sshd","MESSAGE":"Failed password for invalid user demo from 192.0.2.10 port 12345 ssh2"}

def wazuh(identifier="1"):
    return {"id":identifier,"rule":{"groups":["authentication_failed"]},"data":{"srcip":"192.0.2.10"}}

def crowd(identifier=1):
    return {"id":identifier,"scenario":"crowdsecurity/ssh-bf","source":{"scope":"Ip","value":"192.0.2.10"},"events_count":9999,"decisions":[{"type":"ban"}]}

class Bridge(unittest.TestCase):
    def test_journal(self):
        b,m=i.journal(j([record(1),record(2)]))
        self.assertEqual(b.payload(),b"1\t1\t2\tfailure\n2\t2\t2\tfailure\n")
        self.assertEqual(m["coverage"],"partial")
    def test_mixed_boot(self):
        with self.assertRaises(ValueError): i.journal(j([record(1),record(2,"b"*32)]))
    def test_duplicate_cursor(self):
        with self.assertRaises(ValueError): i.journal(j([record(1),record(1)]))
    def test_clock(self):
        with self.assertRaises(ValueError): i.journal(j([record(2),record(1)]))
    def test_empty(self):
        b,m=i.journal(b"")
        self.assertEqual(m["coverage"],"unknown")
        self.assertIsNone(i.aggregate(b,m)["rust_aggregate"])
    def test_alias(self):
        b=i.Batch();b.add(1,"192.0.2.1","failure");b.add(2,"192.0.2.2","failure");b.add(3,None,"change")
        self.assertEqual(b.payload(),b"1\t1\t2\tfailure\n2\t2\t3\tfailure\n3\t3\t1\tchange\n")
    def test_missing_source(self):
        b=i.Batch();b.add(1,None,"failure")
        self.assertTrue(b.gap);self.assertFalse(b.rows)
    def test_cap(self):
        b=i.Batch()
        for _ in range(257): b.add(1,None,"change")
        self.assertEqual(len(b.rows),256);self.assertTrue(b.gap)
    def test_input_cap(self):
        with self.assertRaises(ValueError): list(i.jsonlines(b"x"*262145))
    def test_duplicate_key(self):
        with self.assertRaises(ValueError): list(i.jsonlines(b'{"id":1,"id":2}'))
    def test_wazuh(self):
        r=i.external(j([wazuh(),wazuh()]),"wazuh")
        self.assertEqual(r["matched_alerts"],1);self.assertEqual(r["local_events"],0)
        self.assertNotIn("192.0.2.10",json.dumps(r))
    def test_crowdsec(self):
        r=i.external(json.dumps([crowd()]).encode(),"crowdsec")
        self.assertEqual(r["matched_alerts"],1);self.assertEqual(r["local_events"],0)
        self.assertFalse(r["applied"]);self.assertNotIn("ban",json.dumps(r))
    def test_unsupported(self):
        r=i.external(j([{"id":"1","rule":{"groups":["other"]},"data":{"srcip":"192.0.2.1"}}]),"wazuh")
        self.assertEqual(r["matched_alerts"],0)
    def test_invalid_ip(self):
        r=wazuh();r["data"]["srcip"]="not-ip"
        self.assertEqual(i.external(j([r]),"wazuh")["matched_alerts"],0)
