
from pathlib import Path
import tables
import numpy as np
import pandas as pd

BASE = Path("datasets/cesnet-datazoo/XS")

DATASETS = [
    BASE / "CESNET-TLS-Year22-XS.h5",
    BASE / "CESNET-QUICEXT-25-XS.h5",
]

def inspect_dataset(path):
    print(f"\n{'=' * 65}")
    print(path.name)
    print("=" * 65)

    with tables.open_file(path, mode="r") as h5:
        table = next(h5.walk_nodes("/", classname="Table"))

        for column in ("APP", "CATEGORY"):
            enum = table.coldescrs[column].enum
            mapping = getattr(enum, "_names", {})
            print(f"\n{column} mapping:")
            for name, value in mapping.items():
                print(f"  {value}: {name}")

            values = table.col(column)
            unique, counts = np.unique(values, return_counts=True)

            print(f"\n{column} counts in first daily table:")
            for value, count in zip(unique, counts):
                name = next((name for name, code in mapping.items() if code == value), "unknown")
                print(f"  {value} ({name}): {count}")

        # Inspect one packet sequence
        row = table[0]
        ppi = row["PPI"]
        length = int(row["PPI_LEN"])

        print("\nPPI sample:")
        print("  PPI length:", length)
        for i, channel in enumerate(ppi):
            print(f"  Channel {i}: {channel[:min(length, 8)]}")

for dataset in DATASETS:
    inspect_dataset(dataset)

# Inspect the service map
service_map = BASE / "servicemap.csv"

print("\n" + "=" * 65)
print("SERVICEMAP")
print("=" * 65)

if service_map.exists():
    df = pd.read_csv(service_map, sep=None, engine="python")
    print("Columns:", list(df.columns))
    print("Rows:", len(df))
    print(df.head(12).to_string(index=False))
else:
    print("servicemap.csv not found:", service_map)
