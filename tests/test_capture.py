from unittest.mock import patch

from capture.inspect_pcap import CapturedPacket, _FIELDS, _parse_row, read_pcap


def _row(**overrides: str) -> list[str]:
    values = {
        "frame.time_epoch": "1700000000.125",
        "frame.len": "128",
        "frame.protocols": "eth:ethertype:ip:tcp:tls",
        "ip.src": "192.168.1.4",
        "ip.dst": "20.50.80.215",
        "ipv6.src": "",
        "ipv6.dst": "",
        "tcp.srcport": "54204",
        "tcp.dstport": "443",
        "udp.srcport": "",
        "udp.dstport": "",
    }
    values.update(overrides)
    return [values[field] for field in _FIELDS]


def test_parse_ipv4_tcp_packet() -> None:
    packet = _parse_row(_row())

    assert packet == CapturedPacket(
        timestamp=1700000000.125,
        length=128,
        protocol="TCP",
        source_ip="192.168.1.4",
        destination_ip="20.50.80.215",
        source_port=54204,
        destination_port=443,
    )


def test_parse_ipv6_udp_packet() -> None:
    packet = _parse_row(
        _row(
            **{
                "frame.protocols": "eth:ethertype:ipv6:udp:mdns",
                "ip.src": "",
                "ip.dst": "",
                "ipv6.src": "2001:db8::1",
                "ipv6.dst": "ff02::fb",
                "tcp.srcport": "",
                "tcp.dstport": "",
                "udp.srcport": "5353",
                "udp.dstport": "5353",
            }
        )
    )

    assert packet is not None
    assert (packet.protocol, packet.source_ip, packet.destination_ip) == (
        "UDP",
        "2001:db8::1",
        "ff02::fb",
    )
    assert (packet.source_port, packet.destination_port) == (5353, 5353)


def test_non_transport_packet_has_no_ports() -> None:
    packet = _parse_row(
        _row(
            **{
                "frame.protocols": "eth:arp",
                "ip.src": "",
                "ip.dst": "",
                "tcp.srcport": "",
                "tcp.dstport": "",
            }
        )
    )

    assert packet is not None
    assert packet.protocol == "ARP"
    assert packet.source_port is None
    assert packet.destination_port is None


def test_malformed_row_is_skipped() -> None:
    assert _parse_row(["bad", "row"]) is None
    assert _parse_row(_row(**{"frame.time_epoch": "invalid"})) is None


def test_read_pcap_runs_tshark_and_yields_parsed_packets(tmp_path) -> None:
    pcap = tmp_path / "sample.pcap"
    pcap.touch()
    output = "\t".join(_row()) + "\n"

    with patch("capture.inspect_pcap.shutil.which", return_value="/usr/bin/tshark"):
        with patch(
            "capture.inspect_pcap.subprocess.run",
            return_value=type("Result", (), {"returncode": 0, "stdout": output, "stderr": ""})(),
        ) as run:
            packets = list(read_pcap(pcap))

    assert len(packets) == 1
    assert packets[0].protocol == "TCP"
    command = run.call_args.args[0]
    assert command[:5] == ["tshark", "-n", "-r", str(pcap), "-T"]
    assert "-e" in command
