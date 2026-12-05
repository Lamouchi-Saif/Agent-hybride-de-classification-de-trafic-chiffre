# Hybrid Encrypted Traffic Classification

## 1. Project Overview

This project aims to build a hybrid system for encrypted network traffic classification. It combines machine learning, symbolic reasoning, uncertainty handling and Quality of Service (QoS) mechanisms.

The objective is to classify network flows, make classification decisions, and apply network policies according to the resulting service category.

## 2. Project Objectives

- Capture and analyze encrypted network traffic.
- Manage network flows and extract statistical and temporal features.
- Use machine learning models for traffic classification.
- Apply symbolic rules to identify known services.
- Combine ML predictions and symbolic decisions through hybrid arbitration.
- Reject unknown, uncertain or conflicting classifications.
- Apply QoS policies using DSCP marking and HTB traffic shaping.
- Evaluate classification and network performance.

## 3. Team Responsibilities

| Member | Main responsibility |
|---|---|
| Saif | Data collection, flow management, feature extraction, preprocessing, ML models and explainability |
| Yassine | Symbolic reasoning, hybrid arbitration, unknown-flow handling, DSCP marking and QoS experiments |
| Shared | Integration, testing, comparative evaluation, documentation and demonstrations |

## 4. System Architecture

The intended architecture is:

1. Packet capture
2. Flow management
3. Feature extraction
4. Data preprocessing
5. Machine learning classification
6. Symbolic reasoning
7. Hybrid decision arbitration
8. Unknown-flow rejection
9. QoS policy selection
10. DSCP marking and HTB traffic shaping

The current Mininet demonstration validates the symbolic decision-to-QoS path. The complete live packet-capture and ML pipeline remains subject to integration.

## 5. Technologies

- Python
- TShark / Wireshark
- Scapy
- NumPy, Pandas and SciPy
- Scikit-learn
- SHAP
- Mininet
- Open vSwitch
- iptables
- Linux Traffic Control (`tc`)
- iperf3
- HTB queueing discipline
- Git

## 6. Installation

### 6.1. Tested environment

The development and QoS experiments were performed using:

- Ubuntu 24.04 under WSL2
- Python 3.14.4
- TShark 4.6.4
- Mininet 2.3.0
- Open vSwitch 3.7.1
- iperf3 3.20

The requirements file currently references Python 3.12.16. Python 3.12 is the intended version for reproducible dependency installation. The experiments documented here were performed in the environment described above.

### 6.2. Install system dependencies

On Ubuntu:

```bash
sudo apt update
sudo apt install -y mininet openvswitch-switch iperf3 iproute2 iptables tshark
```

Start Open vSwitch:

```bash
sudo service openvswitch-switch start
sudo ovs-vsctl show
```

Check Mininet:

```bash
sudo mn --test pingall
```

### 6.3. Create the Python environment

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

The dependency list includes scientific computing, machine learning, explainability, experimentation and testing packages.

## 7. Running the Tests

Run the complete unit test suite:

```bash
python3 -m unittest discover -s tests -v
```

The current implementation has **25 passing unit tests**, covering:

- Symbolic classification rules
- Hybrid arbitration
- QoS policy selection
- DSCP rule generation
- Hybrid-to-QoS integration

## 8. Running the QoS Experiments

The Mininet experiments require root privileges and the system networking tools listed above.

### 8.1. Parallel QoS experiment

```bash
sudo python3 scripts/qos_mininet.py
```

This experiment launches two simultaneous TCP traffic flows and compares the priority and standard HTB classes.

### 8.2. Symbolic-to-QoS integration demonstration

```bash
sudo python3 scripts/demo_hybrid_qos.py
```

This demonstration executes the following steps:

1. Classify a flow using symbolic rules.
2. Pass the decision through the arbitration interface.
3. Select a QoS policy.
4. Generate and apply a DSCP marking rule.
5. Direct traffic into the corresponding HTB class.
6. Measure throughput using iperf3.

The demonstration uses synthetic iperf3 TCP flows on ports 443 and 53. These are not actual HTTPS or DNS application sessions. The ML model and live packet capture are not connected to this demonstration; the decisions are produced by symbolic rules.

## 9. Experimental Results

In one recorded integrated Mininet experiment:

| Traffic category | DSCP | HTB class | Received throughput |
|---|---|---|---:|
| TLS_HTTPS (configured priority) | EF | 1:10 | 3.798 Mbit/s |
| DNS (standard) | CS0 | 1:20 | 0.924 Mbit/s |

The priority flow achieved approximately 4.1 times the throughput of the standard flow in this experiment.

These measurements are specific to the tested WSL2/Mininet environment and configuration. They should not be interpreted as general real-world performance guarantees.

The priority mapping used for this demonstration is an experimental configuration, not a universal rule that HTTPS traffic must always receive priority.

## 10. Evidence and Results Directories

- `reports/evidence/`: screenshots documenting tests and experiments.
- `reports/data_understanding/`: data-understanding notes and interpretations.
- `results/`: JSON outputs generated by the QoS experiments.
- `scripts/`: experiment and demonstration scripts.

## 11. Current Implementation Status

### Implemented and tested in the current working tree

- Symbolic service classification rules.
- Hybrid arbitration interface with confidence thresholds.
- Unknown and conflicting decision handling.
- QoS policy selection.
- DSCP marking rule generation and application helper.
- Mininet HTB traffic-shaping experiment.
- Integrated symbolic-to-QoS demonstration.
- 25 passing unit tests.

### Pending integration or further validation

- Connection to the complete ML prediction pipeline.
- Live packet capture connected to flow classification.
- End-to-end integration of feature extraction, preprocessing and classification.
- Comparative evaluation of ML-only, rules-only and fully integrated hybrid approaches.
- Additional performance and robustness experiments.

The status above describes the implementation available in this working tree. Components developed separately by team members must be integrated and tested before being considered part of the complete system.

## 12. Reproducibility

Experiment outputs are stored as JSON files in `results/`. Screenshots of the main validation steps are stored in `reports/evidence/`.

To reproduce the experiments, use the same system dependencies, Python environment, Mininet topology and traffic-shaping configuration described above.
