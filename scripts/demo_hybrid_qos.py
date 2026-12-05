#!/usr/bin/env python3

import json
import os
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mininet.net import Mininet
from mininet.node import OVSSwitch
from mininet.link import TCLink
from mininet.log import setLogLevel, info

from symbolic_rules.engine import classify_by_rules
from integration.hybrid import arbitrate
from qos.policy import decision_to_qos
from qos.marking import apply_dscp_rule


def create_flow_decision(protocol, destination_port):
    features = {
        "protocol": protocol,
        "destination_port": destination_port
    }

    rule_decision = classify_by_rules(features)

    return arbitrate(
        "UNKNOWN",
        0.0,
        rule_decision
    )


def run_experiment():
    os.makedirs("results", exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    result_file = f"results/hybrid_qos_{timestamp}.json"

    priority_file = f"/tmp/hybrid_priority_{timestamp}.json"
    standard_file = f"/tmp/hybrid_standard_{timestamp}.json"

    priority_services = {"TLS_HTTPS"}

    flows = [
        {
            "name": "TLS_HTTPS",
            "port": 443,
            "decision": create_flow_decision("TCP", 443)
        },
        {
            "name": "DNS",
            "port": 53,
            "decision": create_flow_decision("TCP", 53)
        }
    ]

    for flow in flows:
        flow["policy"] = decision_to_qos(
            flow["decision"],
            priority_services
        )

    net = Mininet(
        controller=None,
        switch=OVSSwitch,
        link=TCLink,
        autoSetMacs=True
    )

    h1 = net.addHost("h1", ip="10.0.0.1/24")
    h2 = net.addHost("h2", ip="10.0.0.2/24")
    s1 = net.addSwitch("s1", failMode="standalone")

    net.addLink(h1, s1)
    net.addLink(h2, s1)

    try:
        info("*** Starting Mininet topology\n")
        net.start()

        interface = h1.defaultIntf().name

        info("*** Configuring HTB classes\n")
        h1.cmd(
            f"tc qdisc replace dev {interface} "
            "root handle 1: htb default 20"
        )
        h1.cmd(
            f"tc class replace dev {interface} "
            "parent 1: classid 1:1 htb rate 5mbit ceil 5mbit"
        )
        h1.cmd(
            f"tc class replace dev {interface} "
            "parent 1:1 classid 1:10 htb "
            "rate 3mbit ceil 5mbit prio 0"
        )
        h1.cmd(
            f"tc class replace dev {interface} "
            "parent 1:1 classid 1:20 htb "
            "rate 1mbit ceil 5mbit prio 1"
        )

        h1.cmd(
            f"tc qdisc replace dev {interface} "
            "parent 1:10 handle 10: fq_codel"
        )
        h1.cmd(
            f"tc qdisc replace dev {interface} "
            "parent 1:20 handle 20: fq_codel"
        )

        info("*** Applying DSCP from hybrid decisions\n")
        h1.cmd("iptables -t mangle -F OUTPUT")

        for flow in flows:
            decision = flow["decision"]
            policy = flow["policy"]

            info(
                f"*** {flow['name']}: "
                f"{decision.final_label} / {decision.source} "
                f"-> {policy.dscp} / HTB {policy.htb_class}\n"
            )

            apply_dscp_rule(h1, flow["port"], policy)

        info("*** Configuring HTB filters\n")
        h1.cmd(
            f"tc filter replace dev {interface} parent 1: "
            "protocol ip prio 1 u32 "
            "match ip tos 0xb8 0xfc flowid 1:10"
        )
        h1.cmd(
            f"tc filter replace dev {interface} parent 1: "
            "protocol ip prio 2 u32 "
            "match ip tos 0x00 0xfc flowid 1:20"
        )

        info("*** Starting iperf3 servers\n")
        h2.cmd("iperf3 -s -p 443 -D")
        h2.cmd("iperf3 -s -p 53 -D")
        time.sleep(2)

        info("*** Launching both flows in parallel\n")
        h1.cmd(
            f"iperf3 -c 10.0.0.2 -p 443 -t 10 -J "
            f"> {priority_file} 2>&1 &"
        )
        h1.cmd(
            f"iperf3 -c 10.0.0.2 -p 53 -t 10 -J "
            f"> {standard_file} 2>&1 &"
        )

        time.sleep(13)

        priority_output = h1.cmd(f"cat {priority_file}")
        standard_output = h1.cmd(f"cat {standard_file}")

        priority_result = json.loads(priority_output)
        standard_result = json.loads(standard_output)

        class_stats = h1.cmd(
            f"tc -s class show dev {interface}"
        )
        filter_stats = h1.cmd(
            f"tc -s filter show dev {interface} parent 1:"
        )

        results = {
            "date": timestamp,
            "experiment": "hybrid_decision_to_qos",
            "topology": "h1-s1-h2",
            "capacity_mbit": 5,
            "priority_services_configured": sorted(priority_services),
            "flows": []
        }

        for flow, iperf_result in zip(
            flows,
            [priority_result, standard_result]
        ):
            summary = (
                iperf_result.get("end", {})
                .get("sum_received", {})
            )

            results["flows"].append({
                "service": flow["name"],
                "test_port": flow["port"],
                "hybrid_decision": {
                    "label": flow["decision"].final_label,
                    "source": flow["decision"].source,
                    "confidence": flow["decision"].confidence,
                    "reason": flow["decision"].reason
                },
                "qos_policy": {
                    "category": flow["policy"].category,
                    "dscp": flow["policy"].dscp,
                    "htb_class": flow["policy"].htb_class,
                    "reason": flow["policy"].reason
                },
                "received_mbit": (
                    summary.get("bits_per_second", 0) / 1_000_000
                ),
                "iperf_error": iperf_result.get("error")
            })

        results["htb_statistics"] = class_stats
        results["filter_statistics"] = filter_stats
        results["limitation"] = (
            "Demonstration uses symbolic decisions as hybrid input; "
            "no live ML model or packet capture is connected."
        )

        with open(result_file, "w", encoding="utf-8") as file:
            json.dump(results, file, indent=4)

        info("*** FINAL RESULTS\n")
        for flow in results["flows"]:
            info(
                f"*** {flow['service']} "
                f"({flow['qos_policy']['dscp']}): "
                f"{flow['received_mbit']:.3f} Mbit/s\n"
            )

        info("*** HTB class statistics\n")
        info(class_stats)
        info("*** Filter statistics\n")
        info(filter_stats)
        info(f"*** Results saved: {result_file}\n")

    finally:
        net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    run_experiment()
