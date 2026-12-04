
#!/usr/bin/env python3

"""
CESNET Data Understanding Visualizer

- Scans every daily HDF5 table.
- Calculates exact APP, CATEGORY and PPI_LEN counts.
- Samples flows for detailed behavioral plots.
- Creates plots and CSV reports.
- Does not train any machine learning model.

Expected input:
datasets/cesnet-datazoo/XS/
    CESNET-TLS-Year22-XS.h5
    CESNET-QUICEXT-25-XS.h5
"""

from pathlib import Path
from collections import Counter
import argparse
import csv

import tables
import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


DATASETS = {
    "QUICEXT-25": "CESNET-QUICEXT-25-XS.h5",
}


def get_daily_tables(h5):
    return sorted(
        h5.walk_nodes("/", classname="Table"),
        key=lambda x: x._v_pathname
    )


def get_enum_mapping(table, field):
    """Convert PyTables enum mapping into {integer_id: label}."""
    try:
        enum = table.coldescrs[field].enum
        return {
            int(value): str(name)
            for name, value in enum._names.items()
        }
    except (AttributeError, KeyError, TypeError):
        return {}


def count_field(table, field, chunk_size):
    """Count field values without loading the entire table."""
    counts = Counter()

    for start in range(0, table.nrows, chunk_size):
        stop = min(start + chunk_size, table.nrows)

        values = table.read(
            start=start,
            stop=stop,
            field=field
        )

        counts.update(map(int, values))

    return counts


def save_counter_csv(counts, mapping, output, field):
    with open(output, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "label", "count"])

        for class_id, count in counts.most_common():
            writer.writerow([
                class_id,
                mapping.get(class_id, f"id:{class_id}"),
                count
            ])


def plot_class_distribution(app_counts, cat_counts,
                             app_map, cat_map, output):

    fig, axes = plt.subplots(2, 1, figsize=(14, 11))

    configurations = [
        (axes[0], app_counts, app_map, "APP distribution", 30),
        (axes[1], cat_counts, cat_map, "CATEGORY distribution", 40),
    ]

    for ax, counts, mapping, title, limit in configurations:

        selected = counts.most_common(limit)

        labels = [
            mapping.get(k, f"id:{k}")
            for k, _ in selected
        ]

        values = [v for _, v in selected]
        positions = np.arange(len(values))

        ax.barh(positions, values)
        ax.set_yticks(positions)
        ax.set_yticklabels(labels, fontsize=8)
        ax.invert_yaxis()
        ax.set_xscale("log")
        ax.set_xlabel("Flow count (log scale)")
        ax.set_title(f"{title}: top {len(selected)}")
        ax.grid(axis="x", alpha=0.25)

    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)


def plot_ppi_length(counts, output, dataset):
    lengths = sorted(counts)
    values = [counts[x] for x in lengths]

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.bar(lengths, values)

    ax.set_xlabel("PPI_LEN (valid packet observations)")
    ax.set_ylabel("Number of flows")
    ax.set_title(f"{dataset}: PPI length distribution")
    ax.set_xticks(range(31))
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)


def plot_histogram(values, title, xlabel, output, log_scale=False):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]

    if len(values) == 0:
        return

    fig, ax = plt.subplots(figsize=(10, 5))

    if log_scale:
        values = values[values > 0]

        if len(values):
            bins = np.logspace(
                np.log10(values.min()),
                np.log10(values.max()),
                60
            )
            ax.hist(values, bins=bins)
            ax.set_xscale("log")
    else:
        ax.hist(values, bins=60)

    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Sampled observations")
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)


def plot_direction(ratios, output, dataset):
    fig, ax = plt.subplots(figsize=(9, 5))

    ax.hist(ratios, bins=np.linspace(0, 1, 21))

    ax.set_xlabel("Forward packet fraction")
    ax.set_ylabel("Sampled flows")
    ax.set_title(f"{dataset}: direction balance")
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)


def plot_category_boxplots(rows, category_map, output, dataset):
    category_counts = Counter(
        r["category"] for r in rows if r["category"] >= 0
    )

    selected = [
        cid for cid, _ in category_counts.most_common(10)
    ]

    if len(selected) < 2:
        return

    labels = [
        category_map.get(cid, str(cid))
        for cid in selected
    ]

    size_data = [
        [r["mean_size"] for r in rows
         if r["category"] == cid and np.isfinite(r["mean_size"])]
        for cid in selected
    ]

    ipt_data = [
        [r["mean_ipt"] for r in rows
         if r["category"] == cid and np.isfinite(r["mean_ipt"])]
        for cid in selected
    ]

    fig, axes = plt.subplots(2, 1, figsize=(14, 10))

    axes[0].boxplot(size_data, tick_labels=labels, showfliers=False)
    axes[0].set_title("Mean packet size by category")
    axes[0].set_ylabel("Bytes")
    axes[0].tick_params(axis="x", rotation=35)
    axes[0].grid(axis="y", alpha=0.25)

    axes[1].boxplot(ipt_data, tick_labels=labels, showfliers=False)
    axes[1].set_title("Mean inter-packet time by category")
    axes[1].set_ylabel("Milliseconds")
    axes[1].tick_params(axis="x", rotation=35)
    axes[1].grid(axis="y", alpha=0.25)

    fig.suptitle(dataset)
    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)


def plot_scatter(rows, category_map, output, dataset):
    counts = Counter(
        r["category"] for r in rows if r["category"] >= 0
    )

    selected = {cid for cid, _ in counts.most_common(8)}

    fig, ax = plt.subplots(figsize=(10, 6))

    for cid in selected:
        group = [
            r for r in rows
            if r["category"] == cid
            and np.isfinite(r["mean_size"])
            and np.isfinite(r["mean_ipt"])
        ]

        if not group:
            continue

        ax.scatter(
            [r["mean_size"] for r in group],
            [r["mean_ipt"] for r in group],
            alpha=0.4,
            s=12,
            label=category_map.get(cid, str(cid))
        )

    ax.set_xlabel("Mean packet size (bytes)")
    ax.set_ylabel("Mean IPT (ms)")
    ax.set_title(f"{dataset}: size vs timing by category")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.2)

    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)


def plot_position_profiles(size_sum, size_n, ipt_sum, ipt_n,
                           output, dataset):

    mean_size = np.divide(
        size_sum, size_n,
        out=np.full(30, np.nan),
        where=size_n > 0
    )

    mean_ipt = np.divide(
        ipt_sum, ipt_n,
        out=np.full(30, np.nan),
        where=ipt_n > 0
    )

    positions = np.arange(1, 31)

    fig, axes = plt.subplots(2, 1, figsize=(11, 8))

    axes[0].plot(positions, mean_size, marker="o")
    axes[0].set_title("Mean packet size by packet position")
    axes[0].set_ylabel("Bytes")
    axes[0].grid(alpha=0.25)

    axes[1].plot(positions, mean_ipt, marker="o")
    axes[1].set_title("Mean IPT by packet position")
    axes[1].set_ylabel("Milliseconds")
    axes[1].set_xlabel("Packet position")
    axes[1].grid(alpha=0.25)

    fig.suptitle(dataset)
    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)


def plot_daily_counts(daily, output, dataset):
    names = [x[0] for x in daily]
    counts = [x[1] for x in daily]

    fig, ax = plt.subplots(figsize=(14, 5))

    ax.plot(range(len(counts)), counts, marker=".", linewidth=1)
    ax.set_title(f"{dataset}: flows per daily table")
    ax.set_xlabel("Daily table index")
    ax.set_ylabel("Flow count")
    ax.grid(alpha=0.25)

    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)


def inspect_dataset(name, filename, args, rng):
    file_path = args.data_dir / filename

    if not file_path.exists():
        raise FileNotFoundError(file_path)

    output = args.output_dir / name
    output.mkdir(parents=True, exist_ok=True)

    app_counts = Counter()
    cat_counts = Counter()
    ppi_counts = Counter()
    protocol_counts = Counter()

    flow_rows = []
    packet_sizes = []
    ipts = []
    direction_ratios = []

    size_sum = np.zeros(30)
    size_n = np.zeros(30, dtype=int)
    ipt_sum = np.zeros(30)
    ipt_n = np.zeros(30, dtype=int)

    daily = []
    total_flows = 0
    invalid_ppi = 0
    sampled_flows = 0

    print(f"\nOpening {name}: {file_path}")

    with tables.open_file(file_path, mode="r") as h5:

        daily_tables = get_daily_tables(h5)

        if not daily_tables:
            raise RuntimeError("No HDF5 Table nodes found.")

        app_map = get_enum_mapping(daily_tables[0], "APP")
        cat_map = get_enum_mapping(daily_tables[0], "CATEGORY")

        print(f"Found {len(daily_tables)} daily tables.")

        for table_index, table in enumerate(daily_tables, 1):

            total_flows += table.nrows
            daily.append((table._v_name, table.nrows))

            # Exact counts across all rows.
            app_counts.update(
                count_field(table, "APP", args.chunk_size)
            )
            cat_counts.update(
                count_field(table, "CATEGORY", args.chunk_size)
            )
            ppi_counts.update(
                count_field(table, "PPI_LEN", args.chunk_size)
            )

            if "PROTOCOL" in table.colnames:
                protocol_counts.update(
                    count_field(table, "PROTOCOL", args.chunk_size)
                )

            # Random, reproducible sample from this daily table.
            n = min(args.sample_per_table, table.nrows)

            if n == 0:
                continue

            indices = np.sort(
                rng.choice(table.nrows, size=n, replace=False)
            )

            ppi_data = table.read_coordinates(indices, field="PPI")
            lengths = table.read_coordinates(indices, field="PPI_LEN")
            categories = table.read_coordinates(indices, field="CATEGORY")
            apps = table.read_coordinates(indices, field="APP")

            sampled_flows += n

            for i in range(n):
                length = int(lengths[i])

                if length < 0 or length > 30:
                    invalid_ppi += 1
                    continue

                if length == 0:
                    continue

                ppi = np.asarray(ppi_data[i])

                sizes = ppi[2, :length].astype(float)
                times = ppi[0, :length].astype(float)
                directions = ppi[1, :length]

                # First IPT is the sequence origin, not an interval.
                valid_times = times[1:]

                mean_size = float(np.mean(sizes))
                mean_ipt = (
                    float(np.mean(valid_times))
                    if len(valid_times) else np.nan
                )

                forward_ratio = float(np.mean(directions == 1))

                flow_rows.append({
                    "app": int(apps[i]),
                    "category": int(categories[i]),
                    "ppi_len": length,
                    "mean_size": mean_size,
                    "std_size": float(np.std(sizes)),
                    "mean_ipt": mean_ipt,
                    "forward_ratio": forward_ratio,
                })

                packet_sizes.extend(sizes.tolist())
                ipts.extend(valid_times.tolist())
                direction_ratios.append(forward_ratio)

                size_sum[:length] += sizes
                size_n[:length] += 1

                if length > 1:
                    ipt_sum[1:length] += times[1:length]
                    ipt_n[1:length] += 1

            if table_index % 50 == 0:
                print(f"Processed {table_index}/{len(daily_tables)} tables")

    # Full-dataset CSV reports.
    save_counter_csv(
        app_counts, app_map,
        output / "app_distribution.csv", "APP"
    )

    save_counter_csv(
        cat_counts, cat_map,
        output / "category_distribution.csv", "CATEGORY"
    )

    with open(output / "ppi_len_distribution.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ppi_len", "flow_count"])
        writer.writerows(sorted(ppi_counts.items()))

    with open(output / "daily_flow_counts.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["daily_table", "flow_count"])
        writer.writerows(daily)

    with open(output / "protocol_distribution.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["protocol", "flow_count"])
        writer.writerows(protocol_counts.most_common())

    if flow_rows:
        with open(output / "sampled_flow_features.csv", "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=flow_rows[0].keys())
            writer.writeheader()
            writer.writerows(flow_rows)

    # Plots.
    plot_class_distribution(
        app_counts, cat_counts, app_map, cat_map,
        output / "01_class_distributions.png"
    )

    plot_ppi_length(
        ppi_counts, output / "02_ppi_length_distribution.png", name
    )

    plot_histogram(
        packet_sizes,
        f"{name}: packet payload sizes",
        "Payload size (bytes)",
        output / "03_packet_size_distribution.png",
        log_scale=True
    )

    plot_histogram(
        ipts,
        f"{name}: inter-packet timing",
        "IPT (milliseconds; first packet excluded)",
        output / "04_inter_packet_time_distribution.png",
        log_scale=True
    )

    plot_direction(
        direction_ratios,
        output / "05_direction_balance.png",
        name
    )

    plot_category_boxplots(
        flow_rows, cat_map,
        output / "06_behavior_by_category.png", name
    )

    plot_scatter(
        flow_rows, cat_map,
        output / "07_size_vs_timing_by_category.png", name
    )

    plot_position_profiles(
        size_sum, size_n, ipt_sum, ipt_n,
        output / "08_packet_position_profiles.png", name
    )

    plot_daily_counts(
        daily, output / "09_daily_flow_counts.png", name
    )

    # Summary.
    summary = [
        f"Dataset: {name}",
        f"Total flows scanned: {total_flows:,}",
        f"Daily tables: {len(daily)}",
        f"APP classes: {len(app_counts)}",
        f"CATEGORY classes: {len(cat_counts)}",
        f"Sampled flows: {sampled_flows:,}",
        f"PPI_LEN=0: {ppi_counts.get(0, 0):,}",
        f"PPI_LEN<5: {sum(v for k, v in ppi_counts.items() if k < 5):,}",
        f"PPI_LEN<10: {sum(v for k, v in ppi_counts.items() if k < 10):,}",
        f"PPI_LEN<20: {sum(v for k, v in ppi_counts.items() if k < 20):,}",
        f"Invalid PPI lengths in detailed sample: {invalid_ppi}",
        "",
        "PPI channels:",
        "0 = IPT (ms)",
        "1 = direction (+1/-1)",
        "2 = payload size (bytes)",
        "3 = TCP PUSH (TLS only)",
        "",
        "Full-dataset counts are exact.",
        "Behavioral plots use the deterministic sample.",
        "No ML training was performed.",
    ]

    (output / "SUMMARY.txt").write_text(
        "\n".join(summary), encoding="utf-8"
    )

    print(f"\n{name} complete.")
    print(f"Total flows: {total_flows:,}")
    print(f"APP classes: {len(app_counts)}")
    print(f"CATEGORY classes: {len(cat_counts)}")
    print(f"Output: {output}")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("datasets/cesnet-datazoo/XS")
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("reports/data_understanding")
    )

    parser.add_argument("--sample-per-table", type=int, default=150)
    parser.add_argument("--chunk-size", type=int, default=50000)
    parser.add_argument("--seed", type=int, default=42)

    args = parser.parse_args()

    if args.sample_per_table < 1 or args.chunk_size < 1:
        parser.error("Sample size and chunk size must be positive.")

    args.output_dir.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(args.seed)

    for name, filename in DATASETS.items():
        inspect_dataset(name, filename, args, rng)

    print("\nAll dataset visualizations completed.")


if __name__ == "__main__":
    main()
