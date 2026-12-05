#!/usr/bin/env python3

import json
import os
import time
from datetime import datetime

from mininet.net import Mininet
from mininet.node import OVSSwitch
from mininet.link import TCLink
from mininet.log import setLogLevel, info


def run_experiment():
    os.makedirs("results", exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    result_file = f"results/qos_parallel_{timestamp}.json"

    priority_file = f"/tmp/iperf_priority_{timestamp}.json"
    standard_file = f"/tmp/iperf_standard_{timestamp}.json"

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
        info("*** Starting network\n")
        net.start()

        interface = h1.defaultIntf().name

        info("*** Configuring HTB\n")
        h1.cmd(f"tc qdisc replace dev {interface} root handle 1: htb default 20")
        h1.cmd(f"tc class replace dev {interface} parent 1: classid 1:1 htb rate 5mbit ceil 5mbit")
        h1.cmd(f"tc class replace dev {interface} parent 1:1 classid 1:10 htb rate 3mbit ceil 5mbit prio 0")
        h1.cmd(f"tc class replace dev {interface} parent 1:1 classid 1:20 htb rate 1mbit ceil 5mbit prio 1")

        h1.cmd(f"tc qdisc replace dev {interface} parent 1:10 handle 10: fq_codel")
        h1.cmd(f"tc qdisc replace dev {interface} parent 1:20 handle 20: fq_codel")

        info("*** Configuring DSCP\n")
        h1.cmd("iptables -t mangle -F OUTPUT")
        h1.cmd("iptables -t mangle -A OUTPUT -p tcp --dport 5201 -j DSCP --set-dscp-class EF")
        h1.cmd("iptables -t mangle -A OUTPUT -p tcp --dport 5202 -j DSCP --set-dscp-class CS0")

        h1.cmd(f"tc filter replace dev {interface} parent 1: protocol ip prio 1 u32 match ip tos 0xb8 0xfc flowid 1:10")
        h1.cmd(f"tc filter replace dev {interface} parent 1: protocol ip prio 2 u32 match ip tos 0x00 0xfc flowid 1:20")

        info("*** Starting iperf3 servers\n")
        h2.cmd("iperf3 -s -p 5201 -D")
        h2.cmd("iperf3 -s -p 5202 -D")
        time.sleep(2)

        info("*** Launching both traffic flows in parallel\n")
        h1.cmd(f"iperf3 -c 10.0.0.2 -p 5201 -t 10 -J > {priority_file} 2>&1 &")
        h1.cmd(f"iperf3 -c 10.0.0.2 -p 5202 -t 10 -J > {standard_file} 2>&1 &")

        time.sleep(13)

        priority_output = h1.cmd(f"cat {priority_file}")
        standard_output = h1.cmd(f"cat {standard_file}")

        priority = json.loads(priority_output)
        standard = json.loads(standard_output)

        info("*** Collecting HTB statistics\n")
        class_stats = h1.cmd(f"tc -s class show dev {interface}")
        filter_stats = h1.cmd(f"tc -s filter show dev {interface} parent 1:")

        results = {
            "date": timestamp,
            "experiment": "parallel_qos",
            "topology": "h1-s1-h2",
            "capacity_mbit": 5,
            "priority_class": {
                "dscp": "EF",
                "guaranteed_mbit": 3,
                "htb_priority": 0,
                "iperf": priority
            },
            "standard_class": {
                "dscp": "CS0",
                "guaranteed_mbit": 1,
                "htb_priority": 1,
                "iperf": standard
            },
            "htb_statistics": class_stats,
            "filter_statistics": filter_stats
        }

        with open(result_file, "w", encoding="utf-8") as file:
            json.dump(results, file, indent=4)

        for name, data in [
            ("PRIORITY EF", priority),
            ("STANDARD CS0", standard)
        ]:
            summary = data.get("end", {}).get("sum_received", {})
            rate = summary.get("bits_per_second", 0) / 1_000_000
            info(f"*** {name}: {rate:.3f} Mbit/s\n")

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
