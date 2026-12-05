def build_dscp_rule(destination_port, policy):
    try:
        port = int(destination_port)
    except (TypeError, ValueError):
        raise ValueError("Invalid destination port")

    if not 1 <= port <= 65535:
        raise ValueError("Destination port must be between 1 and 65535")

    if policy.dscp not in {"EF", "CS0"}:
        raise ValueError("Unsupported DSCP class")

    return (
        f"iptables -t mangle -A OUTPUT -p tcp "
        f"--dport {port} -j DSCP --set-dscp-class {policy.dscp}"
    )


def apply_dscp_rule(host, destination_port, policy):
    command = build_dscp_rule(destination_port, policy)
    return host.cmd(command)
