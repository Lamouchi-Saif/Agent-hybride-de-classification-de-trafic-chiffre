from dataclasses import dataclass


@dataclass
class QoSPolicy:
    category: str
    dscp: str
    htb_class: str
    reason: str


def decision_to_qos(decision, priority_services=None):
    priority_services = {
        str(service).upper()
        for service in (priority_services or set())
    }

    label = str(getattr(decision, "final_label", "UNKNOWN")).strip().upper()
    source = str(getattr(decision, "source", "NONE")).strip().upper()
    confidence = getattr(decision, "confidence", 0.0)

    try:
        confidence = float(confidence)
    except (TypeError, ValueError):
        confidence = 0.0

    if (
        not label
        or label == "UNKNOWN"
        or source in {"UNKNOWN", "CONFLICT", "NONE"}
        or confidence <= 0
    ):
        return QoSPolicy(
            "STANDARD",
            "CS0",
            "1:20",
            "Unknown or unreliable classification"
        )

    if label in priority_services:
        return QoSPolicy(
            "PRIORITY",
            "EF",
            "1:10",
            "Service explicitly configured as priority"
        )

    return QoSPolicy(
        "STANDARD",
        "CS0",
        "1:20",
        "Service uses the standard QoS policy"
    )
