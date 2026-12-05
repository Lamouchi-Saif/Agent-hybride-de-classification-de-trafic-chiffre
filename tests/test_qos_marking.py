import unittest

from qos.marking import build_dscp_rule
from qos.policy import QoSPolicy


class TestQoSMarking(unittest.TestCase):

    def test_priority_rule(self):
        policy = QoSPolicy("PRIORITY", "EF", "1:10", "Test")
        rule = build_dscp_rule(5201, policy)
        self.assertIn("--dport 5201", rule)
        self.assertIn("--set-dscp-class EF", rule)

    def test_standard_rule(self):
        policy = QoSPolicy("STANDARD", "CS0", "1:20", "Test")
        rule = build_dscp_rule(5202, policy)
        self.assertIn("--dport 5202", rule)
        self.assertIn("--set-dscp-class CS0", rule)

    def test_invalid_port(self):
        policy = QoSPolicy("STANDARD", "CS0", "1:20", "Test")
        with self.assertRaises(ValueError):
            build_dscp_rule(70000, policy)

    def test_invalid_dscp(self):
        policy = QoSPolicy("TEST", "INVALID", "1:30", "Test")
        with self.assertRaises(ValueError):
            build_dscp_rule(5201, policy)


if __name__ == "__main__":
    unittest.main()
