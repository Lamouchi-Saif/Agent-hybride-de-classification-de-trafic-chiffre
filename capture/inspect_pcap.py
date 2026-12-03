"""Read packet summaries from a PCAP file through TShark."""

from __future__ import annotations

import argparse
import csv
import logging
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Sequence

logger = logging.getLogger(__name__)

_FIELDS = (
    "frame.time_epoch",
    "frame.len",
    "frame.protocols",
    "ip.src",
    "ip.dst",
    "ipv6.src",
    "ipv6.dst",
    "tcp.srcport",
    "tcp.dstport",
    "udp.srcport",
    "udp.dstport",
)


class CaptureReadError(RuntimeError):
    """Raised when a PCAP cannot be read or TShark fails to parse it."""


@dataclass(frozen=True, slots=True)
class CapturedPacket:
    """Observable packet metadata; payload bytes are intentionally omitted."""

    timestamp: float
    length: int
    protocol: str
    source_ip: str | None
    destination_ip: str | None
    source_port: int | None
    destination_port: int | None


def _optional_int(value: str) -> int | None:
    return int(value) if value else None


def _parse_row(row: Sequence[str]) -> CapturedPacket | None:
    """Convert one TShark fields row, returning None for malformed rows."""
    if len(row) != len(_FIELDS):
        logger.warning("Skipping malformed TShark row with %d fields", len(row))
        return None

    (timestamp, length, protocol_stack, ipv4_source, ipv4_destination,
     ipv6_source, ipv6_destination, tcp_source_port, tcp_destination_port,
     udp_source_port, udp_destination_port) = row

    try:
        timestamp_value = float(timestamp)
        length_value = int(length)
        source_port = _optional_int(tcp_source_port or udp_source_port)
        destination_port = _optional_int(tcp_destination_port or udp_destination_port)
    except ValueError:
        logger.warning("Skipping packet row with invalid timestamp, length, or port")
        return None

    if tcp_source_port or tcp_destination_port:
        protocol = "TCP"
    elif udp_source_port or udp_destination_port:
        protocol = "UDP"
    else:
        # Preserve a useful label for packets such as ARP/ICMP; they are not
        # mistaken for TCP/UDP flows and simply have no transport ports.
        protocol = protocol_stack.split(":")[-1].upper() if protocol_stack else "UNKNOWN"

    return CapturedPacket(
        timestamp=timestamp_value,
        length=length_value,
        protocol=protocol,
        source_ip=ipv4_source or ipv6_source or None,
        destination_ip=ipv4_destination or ipv6_destination or None,
        source_port=source_port,
        destination_port=destination_port,
    )


def read_pcap(path: str | Path, *, tshark: str = "tshark") -> Iterator[CapturedPacket]:
    """Yield packet metadata from *path* using the installed TShark binary.

    Both IPv4 and IPv6 addresses are supported. Unsupported packets remain
    inspectable with missing ports. No packet payload is requested from TShark.
    """
    capture_path = Path(path)
    if not capture_path.is_file():
        raise FileNotFoundError(f"PCAP file not found: {capture_path}")
    if shutil.which(tshark) is None:
        raise CaptureReadError(f"TShark executable not found: {tshark}")

    command = [tshark, "-n", "-r", str(capture_path), "-T", "fields"]
    for field in _FIELDS:
        command.extend(("-e", field))
    command.extend(("-E", "separator=,", "-E", "quote=n", "-E", "occurrence=f"))

    try:
        result = subprocess.run(command, check=False, capture_output=True, text=True)
    except OSError as exc:
        raise CaptureReadError(f"Could not run TShark: {exc}") from exc
    if result.returncode:
        detail = result.stderr.strip() or "unknown TShark error"
        raise CaptureReadError(f"TShark could not read {capture_path}: {detail}")

    for row in csv.reader(result.stdout.splitlines(), delimiter=","):
        packet = _parse_row(row)
        if packet is not None:
            yield packet


def _format_port(port: int | None) -> str:
    return str(port) if port is not None else "-"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect packet metadata in a PCAP file")
    parser.add_argument("pcap", type=Path, help="path to the PCAP file")
    args = parser.parse_args(argv)

    try:
        print("Timestamp,Protocol,Source,Destination,Length")
        for packet in read_pcap(args.pcap):
            print(
                f"{packet.timestamp:.6f},{packet.protocol},"
                f"{packet.source_ip or '-'}:{_format_port(packet.source_port)},"
                f"{packet.destination_ip or '-'}:{_format_port(packet.destination_port)},"
                f"{packet.length}"
            )
    except (CaptureReadError, FileNotFoundError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
