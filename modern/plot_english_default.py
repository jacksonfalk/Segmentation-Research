#!/usr/bin/env python3
"""Plot default English AUC results for gold, seg, and rand conditions."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt


CONDITIONS = ("gold", "seg", "rand")
INVENTORY_ORDER = (
    "h_2",
    "h_4",
    "h_10",
    "h_19",
    "phonemic",
    "split2",
    "htk_80",
    "htk_160",
    "htk_320",
)
COLORS = {"gold": "#d28e00", "seg": "#2878b5", "rand": "#8054a6"}
MARKERS = {"gold": "o", "seg": "s", "rand": "^"}


def read_condition(path: Path, expected_condition: str) -> dict[str, tuple[float, float]]:
    if not path.is_file():
        raise FileNotFoundError(f"Missing results file: {path}")

    values: dict[str, tuple[float, float]] = {}
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        required = {"Segmentation", "language", "variation", "context", "dimension", "AUC", "StD"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(f"Unexpected TSV columns in {path}; expected {sorted(required)}")

        for row in reader:
            if row["Segmentation"] != expected_condition or row["language"] != "Eng":
                raise ValueError(f"Unexpected condition or language in {path}: {row}")
            if (int(row["context"]), int(row["dimension"])) != (20, 200):
                raise ValueError(f"Expected default context=20 and dimension=200 in {path}: {row}")
            variation = row["variation"]
            if variation in values:
                raise ValueError(f"Duplicate variation {variation!r} in {path}")
            values[variation] = (float(row["AUC"]), float(row["StD"]))

    if "split2" not in values:
        raise ValueError(f"{path} has no split2 result row")
    return values


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", type=Path, default=Path("res"))
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("res/modern-Eng-default-dotplot.png"),
    )
    args = parser.parse_args()

    results = {
        condition: read_condition(
            args.results_dir / f"modern-Eng-{condition}-default.tsv", condition
        )
        for condition in CONDITIONS
    }

    present = set.union(*(set(values) for values in results.values()))
    inventories = [name for name in INVENTORY_ORDER if name in present]
    inventories.extend(sorted(present - set(inventories)))
    x_positions = {name: index for index, name in enumerate(inventories)}
    offsets = {"gold": -0.18, "seg": 0.0, "rand": 0.18}

    fig, ax = plt.subplots(figsize=(12, 6.5))
    for condition in CONDITIONS:
        values = results[condition]
        names = [name for name in inventories if name in values]
        x = [x_positions[name] + offsets[condition] for name in names]
        auc = [values[name][0] for name in names]
        std = [values[name][1] for name in names]
        ax.errorbar(
            x,
            auc,
            yerr=std,
            fmt=MARKERS[condition],
            color=COLORS[condition],
            label=condition,
            capsize=3,
            markersize=6,
            linestyle="none",
        )

    ax.axhline(0.5, color="#555555", linestyle="--", linewidth=1, label="Chance (AUC = 0.5)")
    ax.set_xticks(range(len(inventories)))
    ax.set_xticklabels(inventories)
    ax.set_xlabel("Inventory / variation")
    ax.set_ylabel("AUC")
    ax.set_ylim(0.45, 0.85)
    ax.set_title("English AUC by inventory (context = 20, dimension = 200)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(title="Segmentation condition", ncols=2)
    fig.text(
        0.5,
        0.015,
        "Error bars show ±1 StD across the 100 scoring repetitions; they are not confidence intervals.",
        ha="center",
        fontsize=9,
    )
    fig.tight_layout(rect=(0, 0.045, 1, 1))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=200, bbox_inches="tight")
    print(f"Saved plot to {args.output}")


if __name__ == "__main__":
    main()
