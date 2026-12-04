
from pathlib import Path

from cesnet_datazoo.datasets import CESNET_TLS_Year22

DATA_ROOT = Path.home() / "datasets" / "cesnet-datazoo"

print("Initializing CESNET-TLS-Year22...")
print("Storage:", DATA_ROOT)

dataset = CESNET_TLS_Year22(
    str(DATA_ROOT),
    size="XS",
)

print("\nDownload/initialization complete.")
print("Dataset:", dataset.name)
print("Database:", dataset.database_path)
print("Available dates:", len(dataset.available_dates))
print("Available applications:", len(dataset.available_classes))

print("\nSample application labels:")
for app in dataset.available_classes[:20]:
    print("-", app)
