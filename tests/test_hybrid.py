import unittest

from integration.hybrid import arbitrate
from symbolic_rules.engine import RuleDecision


class TestHybridArbitration(unittest.TestCase):

    def test_ml_and_rules_agree(self):
        rule = RuleDecision("TLS_HTTPS", 0.90, "TCP_PORT_443", "HTTPS")
        result = arbitrate("TLS_HTTPS", 0.95, rule)
        self.assertEqual(result.final_label, "TLS_HTTPS")
        self.assertEqual(result.source, "HYBRID")

    def test_ml_only(self):
        result = arbitrate("VIDEO", 0.95, None)
        self.assertEqual(result.final_label, "VIDEO")
        self.assertEqual(result.source, "ML")

    def test_rules_only(self):
        rule = RuleDecision("SSH", 0.95, "TCP_PORT_22", "SSH")
        result = arbitrate("UNKNOWN", 0.0, rule)
        self.assertEqual(result.final_label, "SSH")
        self.assertEqual(result.source, "RULES")

    def test_conflicting_predictions(self):
        rule = RuleDecision("SSH", 0.95, "TCP_PORT_22", "SSH")
        result = arbitrate("HTTP", 0.95, rule)
        self.assertEqual(result.final_label, "UNKNOWN")
        self.assertEqual(result.source, "CONFLICT")

    def test_low_ml_confidence(self):
        result = arbitrate("VIDEO", 0.50, None)
        self.assertEqual(result.final_label, "UNKNOWN")

    def test_no_reliable_prediction(self):
        rule = RuleDecision("UNKNOWN", 0.0, "NO_MATCH", "No match")
        result = arbitrate("UNKNOWN", 0.0, rule)
        self.assertEqual(result.final_label, "UNKNOWN")
        self.assertEqual(result.source, "NONE")

    def test_invalid_ml_confidence(self):
        result = arbitrate("VIDEO", "invalid", None)
        self.assertEqual(result.final_label, "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
