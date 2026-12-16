"""Synthetic tests / Testes sintéticos."""
import io
import unittest
import uim

def event(ip="192.0.2.10"):
    return {"schema": "uim.event.v1", "type": "auth.failure", "source": ip}

class CoreTests(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.core = uim.Core(clock=lambda: self.now, key=b"test")

    def test_threshold(self):
        for _ in range(4):
            self.assertEqual(self.core.evaluate(event())["code"], "observe")
        result = self.core.evaluate(event())
        self.assertEqual(result["code"], "alert")
        self.assertEqual(result["action"], "none")
        self.assertNotIn("192.0.2.10", str(result))

    def test_expiration(self):
        for _ in range(4):
            self.core.evaluate(event())
        self.now = 60
        self.assertEqual(self.core.evaluate(event())["count"], 1)

    def test_separate_sources(self):
        for _ in range(4):
            self.core.evaluate(event())
        self.assertEqual(self.core.evaluate(event("198.51.100.2"))["count"], 1)

    def test_invalid(self):
        for value in (None, [], {}, event("not-an-ip"), event("fe80::1%eth0")):
            self.assertEqual(self.core.evaluate(value)["code"], "uncertain")

    def test_capacity(self):
        core = uim.Core(clock=lambda: 0, max_sources=2)
        for ip in ("192.0.2.1", "192.0.2.2"):
            core.evaluate(event(ip))
        self.assertTrue(core.evaluate(event("192.0.2.3"))["capacity_eviction"])
        self.assertEqual(len(core.states), 2)

    def test_journal(self):
        record = {"_COMM": "sshd", "MESSAGE": "Failed password for invalid user demo from 192.0.2.1 port 12345 ssh2"}
        self.assertEqual(self.core.evaluate(record, "journal")["code"], "observe")
        record["_COMM"] = "other"
        self.assertEqual(self.core.evaluate(record, "journal")["code"], "ignored")

    def test_bounded_input(self):
        lines = io.BytesIO(b"x" * (uim.MAX_LINE + 20) + b"\n{}\n")
        self.assertEqual(list(uim.records(lines)), [None, {}])

    def test_bad_json(self):
        self.assertEqual(list(uim.records(io.BytesIO(b"not-json\n\xff\n"))), [None, None])

if __name__ == "__main__":
    unittest.main()
