import unittest

from symbolic_rules.engine import classify_by_rules


class TestSymbolicRules(unittest.TestCase):

    def test_dns_udp(self):
        result = classify_by_rules({
            "protocol": "UDP",
            "source_port": 50000,
            "destination_port": 53
        })
        self.assertEqual(result.service_hint, "DNS")

    def test_ssh_tcp(self):
        result = classify_by_rules({
            "protocol": "TCP",
            "source_port": 22,
            "destination_port": 50000
        })
        self.assertEqual(result.service_hint, "SSH")

    def test_https_tcp(self):
        result = classify_by_rules({
            "protocol": "TCP",
            "source_port": 50000,
            "destination_port": 443
        })
        self.assertEqual(result.service_hint, "TLS_HTTPS")

    def test_quic_udp(self):
        result = classify_by_rules({
            "protocol": "UDP",
            "source_port": 50000,
            "destination_port": 443
        })
        self.assertEqual(result.service_hint, "QUIC")

    def test_unknown_port(self):
        result = classify_by_rules({
            "protocol": "TCP",
            "source_port": 50000,
            "destination_port": 50001
        })
        self.assertEqual(result.service_hint, "UNKNOWN")

    def test_unsupported_protocol(self):
        result = classify_by_rules({
            "protocol": "ICMP",
            "source_port": 50000,
            "destination_port": 53
        })
        self.assertEqual(result.service_hint, "UNKNOWN")

    def test_conflicting_ports(self):
        result = classify_by_rules({
            "protocol": "TCP",
            "source_port": 22,
            "destination_port": 80
        })
        self.assertEqual(result.service_hint, "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
