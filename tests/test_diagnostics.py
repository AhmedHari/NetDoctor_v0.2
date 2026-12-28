"""Offline tests; loopback probes are real, error fixtures are clearly mocked."""
import socket
import shutil
import os
import unittest
from unittest.mock import patch
from app import diagnostics as d

class DiagnosticsTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("ping") or os.path.exists("/sbin/ping"), "System ping not installed")
    def test_real_loopback_ping(self):
        result = d.ping("127.0.0.1")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["sent"], 4)
        self.assertEqual(result["received"], 4)
        self.assertEqual(result["loss_pct"], 0.0)
        self.assertIsNotNone(result["avg_ms"])

    def test_real_tcp_open_then_closed(self):
        server = socket.socket()
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        port = server.getsockname()[1]
        self.assertEqual(d.tcp("127.0.0.1", port)["status"], "ok")
        server.close()
        self.assertEqual(d.tcp("127.0.0.1", port)["status"], "failed")

    def test_local_dns_and_mocked_failure(self):
        self.assertEqual(d.dns("localhost")["status"], "ok")
        with patch.object(d.socket, "getaddrinfo", side_effect=socket.gaierror("fixture")):
            self.assertEqual(d.dns("fixture.invalid")["status"], "failed")

    def test_unparseable_ping_is_unavailable(self):
        with patch.object(d, "command", return_value=("", None)):
            result = d.ping("127.0.0.1")
        self.assertEqual(result["status"], "unavailable")
        self.assertIsNone(result["loss_pct"])
        self.assertIsNone(result["avg_ms"])

    def test_linux_ping_fixture(self):
        r=d.parse_ping("4 packets transmitted, 3 received, 25% packet loss, time 3000ms\nrtt min/avg/max/mdev = 1.0/2.0/3.0/0.5 ms")
        self.assertEqual((r["loss_pct"],r["avg_ms"],r["variation_ms"]),(25,2,0.5))
    def test_macos_ping_fixture(self):
        r=d.parse_ping("4 packets transmitted, 4 packets received, 0.0% packet loss\nround-trip min/avg/max/stddev = 1.0/2.0/3.0/0.4 ms")
        self.assertEqual((r["status"],r["variation_ms"]),("ok",0.4))
    def test_no_reply_fixture(self):
        r=d.parse_ping("4 packets transmitted, 0 received, 100% packet loss")
        self.assertEqual(r["status"],"no_reply")
        self.assertIsNone(r["avg_ms"])
    def test_rule_for_dns_failure(self):
        route = {"gateway":"127.0.0.1", "ip":"127.0.0.1"}
        tips = d.recommendations(route, {"status":"ok"}, {"loss_pct":0, "avg_ms":1}, {"status":"failed"}, {"status":"ok"})
        self.assertTrue(any("DNS failed" in tip for tip in tips))

if __name__ == "__main__":
    unittest.main()
