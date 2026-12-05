import unittest

from integration.hybrid import HybridDecision
from qos.policy import decision_to_qos
from qos.marking import build_dscp_rule


class TestHybridQoS(unittest.TestCase):

    def test_hybrid_priority_to_ef(self):
        decision = HybridDecision(
            "TLS_HTTPS", "HYBRID", 0.95, "ML and rules agree"
        )
        policy = decision_to_qos(decision, {"TLS_HTTPS"})
        rule = build_dscp_rule(5201, policy)

        self.assertEqual(policy.category, "PRIORITY")
        self.assertEqual(policy.htb_class, "1:10")
        self.assertIn("--set-dscp-class EF", rule)

    def test_rules_only_to_standard(self):
        decision = HybridDecision(
            "DNS", "RULES", 0.95, "Symbolic rule accepted"
        )
        policy = decision_to_qos(decision)
        rule = build_dscp_rule(5202, policy)

        self.assertEqual(policy.category, "STANDARD")
        self.assertEqual(policy.htb_class, "1:20")
        self.assertIn("--set-dscp-class CS0", rule)

    def test_conflict_to_standard(self):
        decision = HybridDecision(
            "UNKNOWN", "CONFLICT", 0.0, "Conflicting predictions"
        )
        policy = decision_to_qos(decision, {"TLS_HTTPS"})
        rule = build_dscp_rule(5202, policy)

        self.assertEqual(policy.category, "STANDARD")
        self.assertIn("--set-dscp-class CS0", rule)


if __name__ == "__main__":
    unittest.main()
