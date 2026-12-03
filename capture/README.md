# Traffic Capture

Packet acquisition and packet metadata inspection using TShark.

## Inspect a PCAP

With TShark installed, run this from the project root:

```sh
python -m capture.inspect_pcap capture/pcaps/test_wlan0.pcap
```

Each output row contains the packet timestamp (Unix seconds), parsed
protocol, source IP and port, destination IP and port, and captured packet
length. IPv4 and IPv6 are supported. Non-TCP/UDP packets (for example ARP)
are shown with `-` for unavailable ports. The reader does not request packet
payloads and does not group packets into flows.

The Python reader has no third-party dependency; it invokes the TShark binary
already used for capture and PCAP inspection.

## Status

Capture milestone 1: PCAP packet metadata can be inspected. Live capture and
flow management are separate follow-up work.
