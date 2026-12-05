from dataclasses import dataclass


@dataclass
class RuleDecision:
    service_hint: str
    confidence: float
    matched_rule: str
    reason: str


def _get_port(features, *names):
    for name in names:
        value = features.get(name)
        if value is not None:
            try:
                return int(value)
            except (TypeError, ValueError):
                return None
    return None


def classify_by_rules(features):
    protocol = str(features.get("protocol", "")).upper()

    if protocol not in ("TCP", "UDP"):
        return RuleDecision(
            "UNKNOWN", 0.0, "NO_RULE",
            "Unsupported or missing transport protocol"
        )

    source_port = _get_port(features, "source_port", "src_port")
    destination_port = _get_port(features, "destination_port", "dst_port")

    if source_port is None and destination_port is None:
        return RuleDecision(
            "UNKNOWN", 0.0, "NO_RULE",
            "No valid source or destination port"
        )

    rules = {
        ("TCP", 22): ("SSH", 0.95),
        ("TCP", 53): ("DNS", 0.95),
        ("UDP", 53): ("DNS", 0.95),
        ("TCP", 80): ("HTTP", 0.95),
        ("TCP", 443): ("TLS_HTTPS", 0.90),
        ("UDP", 443): ("QUIC", 0.90),
    }

    decisions = []

    for port in (source_port, destination_port):
        if port is not None and (protocol, port) in rules:
            service, confidence = rules[(protocol, port)]
            decisions.append((service, confidence, port))

    if not decisions:
        return RuleDecision(
            "UNKNOWN", 0.0, "NO_MATCH",
            "No symbolic rule matched the observed ports"
        )

    services = {decision[0] for decision in decisions}

    if len(services) > 1:
        return RuleDecision(
            "UNKNOWN", 0.0, "CONFLICT",
            "Source and destination ports suggest different services"
        )

    service, confidence, port = decisions[0]

    return RuleDecision(
        service,
        confidence,
        f"{protocol}_PORT_{port}",
        f"Matched {protocol} port {port}"
    )
