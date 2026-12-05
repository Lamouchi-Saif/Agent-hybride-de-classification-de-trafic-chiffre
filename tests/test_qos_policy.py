import unittest

from integration.hybrid import HybridDecision
from qos.policy import decision_to_qos


class TestQoSPolicy(unittest.TestCase):

    def test_configured_service_is_priority(self):
        decision = HybridDecision("TLS_HTTPS", "HYBRID", 0.95, "Agreement")
        policy = decision_to_qos(decision, {"TLS_HTTPS"})

        self.assertEqual(policy.category, "PRIORITY")
        self.assertEqual(policy.dscp, "EF")
        self.assertEqual(policy.htb_class, "1:10")

    def test_known_service_defaults_to_standard(self):
        decision = HybridDecision("DNS", "RULES", 0.95, "Rule matched")
        policy = decision_to_qos(decision)

        self.assertEqual(policy.category, "STANDARD")
        self.assertEqual(policy.dscp, "CS0")

    def test_unknown_is_never_priority(self):
        decision = HybridDecision("UNKNOWN", "NONE", 0.0, "No decision")
        policy = decision_to_qos(decision, {"UNKNOWN", "DNS"})

        self.assertEqual(policy.category, "STANDARD")
        self.assertEqual(policy.dscp, "CS0")

    def test_conflict_is_never_priority(self):
        decision = HybridDecision("TLS_HTTPS", "CONFLICT", 0.0, "Conflict")
        policy = decision_to_qos(decision, {"TLS_HTTPS"})

        self.assertEqual(policy.category, "STANDARD")
        self.assertEqual(policy.dscp, "CS0")


if __name__ == "__main__":
    unittest.main()
