
from pathlib import Path
import tables
import numpy as np

DATASET_DIR = (
    Path(__file__).resolve().parent.parent
    / "datasets" / "cesnet-datazoo" / "XS"
)

DATASETS = [
    "CESNET-TLS-Year22-XS.h5",
    "CESNET-QUICEXT-25-XS.h5",
]


def inspect(filename):
    path = DATASET_DIR / filename

    print(f"\n{'=' * 65}\n{filename}\n{'=' * 65}")

    if not path.exists():
        print("ERROR: File not found")
        return

    with tables.open_file(path, "r") as h5:
        daily = list(h5.root.flows._f_iter_nodes(classname="Table"))
        total = sum(t.nrows for t in daily)

        print(f"Size: {path.stat().st_size / 1024**2:.1f} MB")
        print(f"Daily tables: {len(daily)}")
        print(f"Total flows: {total:,}")
        print(f"Date range: {daily[0]._v_name} - {daily[-1]._v_name}")

        table = next((t for t in daily if t.nrows), None)
        if table is None:
            print("No sample records")
            return

        print("\nFEATURE SCHEMA:")
        for name, desc in table.description._v_colobjects.items():
            print(f"  {name}: {desc}")

        print("\nSAMPLE VALUES:")
        record = table[0]

        for name in table.colnames:
            value = record[name]

            if isinstance(value, np.ndarray):
                value = f"shape={value.shape}, dtype={value.dtype}, sample={value.flatten()[:5]}"
            elif isinstance(value, bytes):
                value = value[:80]

            print(f"  {name}: {value}")


for dataset in DATASETS:
    try:
        inspect(dataset)
    except Exception as e:
        print(f"ERROR inspecting {dataset}: {e}")

print("\nInspection complete.")
