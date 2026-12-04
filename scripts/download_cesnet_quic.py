from pathlib import Path

from cesnet_datazoo.datasets import CESNET_QUICEXT_25

DATA_ROOT = Path.home() / "datasets" / "cesnet-datazoo"

print("Initializing CESNET-QUICEXT-25...")

dataset = CESNET_QUICEXT_25(
    str(DATA_ROOT),
    size="XS",
)

print("\nDataset initialized successfully.")
print("Dataset name:", dataset.name)
print("Database path:", dataset.database_path)
print("Available classes:", len(dataset.available_classes))
print("Available dates:", len(dataset.available_dates))