# Hybrid Encrypted Traffic Classification Agent

## Project Overview

An agent for early classification of encrypted network traffic
using machine learning, symbolic rules, unknown-flow rejection
and Quality of Service (QoS).

## Project Objectives

- Capture and analyze encrypted network traffic.
- Identify TCP and UDP flows.
- Extract features from the first N packets.
- Classify traffic using Random Forest.
- Experiment with a 1D CNN.
- Combine ML predictions with symbolic rules.
- Reject insufficiently confident or unknown flows.
- Apply QoS policies based on classification decisions.
- Evaluate classification performance and network impact.

## Team Responsibilities

### Saif — Data, Perception and Machine Learning

- Traffic capture
- Flow management
- Feature extraction
- Preprocessing
- Random Forest
- CNN 1D
- ML evaluation
- SHAP explainability (coordinate with QoS owner)

### Yassine — Symbolic Reasoning and QoS

- Symbolic rule engine
- Hybrid arbitration
- Unknown-flow rejection
- Evasion testing
- DSCP and HTB
- Mininet experiments

### Shared Responsibilities

- Module integration
- Interface definition
- Integration testing
- Comparative experiments
- Scientific report and demonstrations

## Architecture

Packet Capture
    |
    v
Flow Management
    |
    v
Feature Extraction
    |
    v
Preprocessing
    |
    v
Machine Learning
    |
    v
Hybrid Integration
    |
    v
Final Decision and QoS

## Technology Stack

- Kali Linux
- Python 3.15
- Wireshark / TShark
- tcpdump
- Scapy
- CICFlowMeter
- NumPy / Pandas
- Scikit-learn
- PyTorch (optional CNN)
- SHAP
- Git

## Environment Setup

Create the virtual environment:

    uv venv --python 3.15.2 .venv

Activate it:

    source .venv/bin/activate

Upgrade pip:

    python -m pip install --upgrade pip

Install project dependencies:

    pip install -r requirements.txt

## Running Tests

    python -m pytest tests/

## Dataset Organization

- datasets/raw: Original PCAP and source datasets.
- datasets/processed: Extracted and processed features.

Large datasets and PCAP files should not be committed to Git.

## Experimental Scenarios

1. ML-only classification
2. Rules-only classification
3. Hybrid classification

Evaluation should include classification metrics,
early prediction performance and unknown-flow detection.

## Project Status

Initial repository scaffold.
Implementation has not started.

## Reproducibility

Record dataset versions, random seeds, feature definitions,
model configurations and dependency versions.

## License

Academic project. License to be determined.
