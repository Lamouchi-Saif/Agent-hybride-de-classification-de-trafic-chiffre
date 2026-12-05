from dataclasses import dataclass

from symbolic_rules.engine import RuleDecision


@dataclass
class HybridDecision:
    final_label: str
    source: str
    confidence: float
    reason: str


def arbitrate(
    ml_label,
    ml_confidence,
    rule_decision,
    ml_threshold=0.80,
    rule_threshold=0.90
):
    ml_label = str(ml_label or "UNKNOWN").strip()
    ml_label = ml_label if ml_label else "UNKNOWN"

    try:
        ml_confidence = float(ml_confidence)
    except (TypeError, ValueError):
        ml_confidence = 0.0

    if not 0.0 <= ml_confidence <= 1.0:
        ml_confidence = 0.0

    rule_label = "UNKNOWN"
    rule_confidence = 0.0

    if isinstance(rule_decision, RuleDecision):
        rule_label = str(rule_decision.service_hint).strip()
        rule_confidence = rule_decision.confidence

    ml_valid = (
        ml_label.upper() != "UNKNOWN"
        and ml_confidence >= ml_threshold
    )

    rule_valid = (
        rule_label.upper() != "UNKNOWN"
        and rule_confidence >= rule_threshold
    )

    if ml_valid and rule_valid:
        if ml_label.upper() == rule_label.upper():
            return HybridDecision(
                ml_label,
                "HYBRID",
                min(ml_confidence, rule_confidence),
                "ML and symbolic rules agree"
            )

        return HybridDecision(
            "UNKNOWN",
            "CONFLICT",
            0.0,
            "ML and symbolic rules predict different classes"
        )

    if ml_valid:
        return HybridDecision(
            ml_label,
            "ML",
            ml_confidence,
            "Accepted ML prediction above confidence threshold"
        )

    if rule_valid:
        return HybridDecision(
            rule_label,
            "RULES",
            rule_confidence,
            "Accepted symbolic rule above confidence threshold"
        )

    return HybridDecision(
        "UNKNOWN",
        "NONE",
        0.0,
        "No reliable classification available"
    )
