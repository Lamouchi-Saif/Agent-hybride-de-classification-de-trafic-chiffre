#!/usr/bin/env bash

set -euo pipefail

PROJECT_DIR="${1:-$HOME/Desktop/rx_HD/encrypted-traffic-agent}"

echo "[+] Creating project at: $PROJECT_DIR"

mkdir -p "$PROJECT_DIR"
cd "$PROJECT_DIR"

# --------------------------------------------------
# 1. Directory structure
# --------------------------------------------------

directories=(
    capture
    flow_management
    feature_extraction
    preprocessing
    ml/random_forest
    ml/cnn_1d
    ml/explainability
    integration
    datasets/raw
    datasets/processed
    experiments/ml_only
    tests/unit
    tests/integration
    results
    docs/architecture
    docs/report
    scripts
)

for directory in "${directories[@]}"; do
    mkdir -p "$directory"
done

# --------------------------------------------------
# 2. Python package initialization
# --------------------------------------------------

python_packages=(
    capture
    flow_management
    feature_extraction
    preprocessing
    ml
    ml/random_forest
    ml/cnn_1d
    ml/explainability
)

for package in "${python_packages[@]}"; do
    touch "$package/__init__.py"
done

# --------------------------------------------------
# 3. Git placeholders
# --------------------------------------------------

touch datasets/raw/.gitkeep
touch datasets/processed/.gitkeep
touch results/.gitkeep

# --------------------------------------------------
# 4. README files
# --------------------------------------------------

write_readme() {
    local file="$1"
    local title="$2"
    local description="$3"

    if [[ ! -f "$file" ]]; then
        cat > "$file" <<EOF
# $title

$description

## Responsibilities

To be defined during implementation.

## Status

Initial project scaffold.
EOF
    fi
}

write_readme capture/README.md \
    "Traffic Capture" \
    "Packet acquisition using TShark, Wireshark and tcpdump."

write_readme flow_management/README.md \
    "Flow Management" \
    "Bidirectional TCP and UDP flow identification and lifecycle management."

write_readme feature_extraction/README.md \
    "Feature Extraction" \
    "Extraction of traffic characteristics from the first N packets."

write_readme preprocessing/README.md \
    "Preprocessing" \
    "Feature validation, missing-value handling and transformations."

write_readme ml/random_forest/README.md \
    "Random Forest" \
    "Reference machine-learning classifier."

write_readme ml/cnn_1d/README.md \
    "CNN 1D" \
    "Experimental one-dimensional convolutional neural network."

write_readme ml/explainability/README.md \
    "Explainability" \
    "SHAP-based explanations for model predictions."

write_readme integration/README.md \
    "Integration" \
    "Interfaces between Saif's ML pipeline and Yassine's modules."

write_readme datasets/README.md \
    "Datasets" \
    "Raw and processed datasets. Do not commit large PCAP files."

write_readme experiments/README.md \
    "Experiments" \
    "Experimental configurations and reproducible evaluations."

write_readme tests/README.md \
    "Tests" \
    "Unit and integration tests."

write_readme docs/README.md \
    "Documentation" \
    "Architecture, technical documentation and scientific report."

write_readme scripts/README.md \
    "Scripts" \
    "Utility scripts for setup, processing and experiments."

# --------------------------------------------------
# 5. Main README
# --------------------------------------------------

if [[ ! -f README.md ]]; then
cat > README.md <<'EOF'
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
EOF
fi

# --------------------------------------------------
# 6. Requirements placeholder
# --------------------------------------------------

if [[ ! -f requirements.txt ]]; then
cat > requirements.txt <<'EOF'
# Initial dependencies — versions will be pinned after validation.

numpy
pandas
scipy
scikit-learn
matplotlib
seaborn
shap
scapy
joblib
jupyter
pytest

# Install PyTorch separately after validating Python compatibility.
EOF
fi

# --------------------------------------------------
# 7. Git ignore
# --------------------------------------------------

if [[ ! -f .gitignore ]]; then
cat > .gitignore <<'EOF'
# Python
__pycache__/
*.py[cod]
*.egg-info/
.venv/
venv/

# Jupyter
.ipynb_checkpoints/

# IDE
.vscode/
.idea/

# Data
datasets/raw/*
datasets/processed/*
!datasets/raw/.gitkeep
!datasets/processed/.gitkeep

# Results
results/*
!results/.gitkeep

# Logs
*.log

# Environment
.env
.env.*
!.env.example
EOF
fi

echo
echo "[+] Project structure created successfully."
echo "[+] Location: $PROJECT_DIR"
echo
echo "[+] Next steps:"
echo "    cd \"$PROJECT_DIR\""
echo "    source .venv/bin/activate"
echo "    git init"
echo
echo "[+] Project tree:"
find . -maxdepth 3 -print | sort
