#!/usr/bin/env python
# -*- coding: utf-8 -*-
from __future__ import annotations
import csv
import copy
from itertools import product
from pathlib import Path
from typing import Iterable, IO, Optional, Tuple
import time

# --------------------------------------------------------------------------- #
# Type aliases
# --------------------------------------------------------------------------- #
motif_lines=[]

CV = Tuple[int, int]
def _cv_order_key(cv: CV) -> Tuple[int, int, int]:
    """Ascending order of connection-vector modulus, then lexicographic."""
    dx, dy = cv
    return (dx * dx + dy * dy, dx, dy)

def generate_delta_patterns_set(X_i, delta_phi, c_max: int):
    delta_patterns = []
    delta_patterns.append((delta_phi,))
    for con_pat in X_i:
        new_cp = copy.deepcopy(con_pat)
        new_cp += (delta_phi,)
        if len(new_cp) <= c_max:
            delta_patterns.append(new_cp)
    return delta_patterns


def is_connected(R_k, X_k) -> bool:
    hit_tab = {}
    rx_max =0
    ry_max = 0
    for r in R_k:
        hit_tab.setdefault(r, 1)
        if r[0] > rx_max:
            rx_max = r[0]
        if r[1] > ry_max:
            ry_max = r[1]
    cp_end_x_max = 0
    cp_end_y_max =0
    for r, cp in zip(R_k, X_k):
        for c in cp:
            cp_end_x = r[0] + c[0]
            cp_end_y = r[1] + c[1]
            if (cp_end_x, cp_end_y) not in hit_tab:
                hit_tab[(cp_end_x, cp_end_y)] = 1
            else:
                hit_tab[(cp_end_x, cp_end_y)] += 1
            if cp_end_x > cp_end_x_max:cp_end_x_max = cp_end_x
            if cp_end_y > cp_end_y_max:cp_end_y_max = cp_end_y

    if cp_end_x_max<=rx_max or cp_end_y_max <=ry_max:return False

    for r, cp in zip(R_k, X_k):
        for c in cp:#是否存在某向量起点、终点度数皆为1，即inner 非连通;
            if hit_tab[(r[0], r[1])] == 1 and hit_tab[(r[0] + c[0], r[1] + c[1])] == 1:
                return False

    return True


# --------------------------------------------------------------------------- #
# 1. Progressive subset generation  (algorithm line 6: Subsets(Phi))
# --------------------------------------------------------------------------- #

def generate_motifs(
        Phi: Iterable[CV],
        Rs,
        c_max: int = 2,
        pruning: bool = True,
        conn_check: bool = True,
        logout: bool = True,
        log_stream: Optional[IO[str]] = None,
) -> dict:
    """Enumerate motif candidates.

    When ``logout`` is enabled, every accepted motif is written to ``log_stream``
    as a block of ``position: connection_patterns`` lines terminated by ``===``.
    The block is followed by the partial ``time consumption`` summary. When
    ``log_stream`` is ``None``, the text falls back to standard output.
    """

    Phi_ord = sorted(set(map(tuple, Phi)), key=_cv_order_key)

    t0 = time.perf_counter()
    cnt = 0
    # ---- connection-vector level: progressive subsets --------------------- #
    Phi_i = []
    X_i = []  # connection pattern set
    for delta_phi in Phi_ord:
        Phi_i.append(delta_phi)

        delta_X_i = generate_delta_patterns_set(X_i, delta_phi, c_max)
        X_i = X_i + delta_X_i
        for R_k in Rs:
            d = len(R_k)
            if len(X_i) <= d:
                break
            if pruning:
                X_i_search_space = delta_X_i
            else:
                X_i_search_space = X_i

            for X_k in product(X_i_search_space, repeat=d):  # if pruning
                if len(set(X_k)) == 1 and d != 1:
                    continue
                if conn_check and not is_connected(R_k, X_k): continue
                for pos, cp in zip(R_k, X_k):
                    cp_list = [list(item) for item in cp]
                    if pruning and conn_check:
                        motif_lines.append("{}:\t{}".format(tuple(pos), cp_list))
                if pruning and conn_check:
                    motif_lines.append("===")

                cnt += 1
    t1 = time.perf_counter()

    results = {
        "motifs": cnt,
        "c_max": c_max,
        "pruning": pruning,
        "conn_check": conn_check,
        "time_ms": (t1 - t0) * 1000,
        "time consumption": "{:.2f} ms".format((t1 - t0) * 1000),
    }

    return results


def save_results(results: list[dict], output_dir: Path) -> None:
    """Write experiment results as a CSV table and a two-panel bar chart."""
    csv_path = output_dir / "plams_summary.csv"
    fieldnames = ["c_max", "pruning", "conn_check", "motifs", "time_ms"]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for result in results:
            writer.writerow({field: result[field] for field in fieldnames})

    import matplotlib.pyplot as plt

    labels = [
        "c={c_max}, prune={pruning}, conn={conn_check}".format(**result)
        for result in results
    ]
    colors = ["tab:blue" if result["c_max"] == 2 else "tab:orange" for result in results]
    fig, axes = plt.subplots(1, 2, figsize=(15, 5))

    for axis, key, title, ylabel in (
            (axes[0], "motifs", "Motif candidate count", "Candidates"),
            (axes[1], "time_ms", "Execution time", "Time (ms)"),
    ):
        bars = axis.bar(labels, [result[key] for result in results], color=colors)
        axis.set_title(title)
        axis.set_ylabel(ylabel)
        axis.set_yscale('log')
        axis.tick_params(axis="x", labelrotation=35)
        for tick in axis.get_xticklabels():
            tick.set_horizontalalignment("right")
        for bar in bars:
            axis.annotate(
                "{:.0f}".format(bar.get_height()) if key == "motifs"
                else "{:.2f}".format(bar.get_height()),
                (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                ha="center",
                va="bottom",
                fontsize=8,
            )
    fig.tight_layout()
    png_path = output_dir / "plams_summary.png"
    fig.savefig(png_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("Results table: {}".format(csv_path))
    print("Results chart: {}".format(png_path))


MOTIF_COUNT_HEADER = "# motifs: {}"
CONFIG_FIELDS = ("c_max", "pruning", "conn_check")

def writelines(filename, lines):
    """Write a list of strings to a text file, one per line."""
    with open(filename, 'w') as f:
        f.write('\n'.join(lines))

def save_motif_log(results: list[dict], output_dir: Path) -> Path:
    """Re-run each configuration with motif logging enabled and write every
    motif to ``plams_motifs.txt`` instead of the console."""
    log_path = output_dir / "plams_motifs.txt"
    with log_path.open("w", encoding="utf-8") as log_stream:
        for result in results:
            config = {field: result[field] for field in CONFIG_FIELDS}
            log_stream.write(MOTIF_COUNT_HEADER.format(result["motifs"]) + "\n")
            log_stream.write(
                "# {}\n".format(
                    ", ".join("{}={}".format(k, v) for k, v in config.items())
                )
            )
            rerun = generate_motifs(Phi, Rs, logout=True, log_stream=log_stream, **config)
            if rerun["motifs"] != result["motifs"]:
                print(
                    "Motif count changed for {}: {:.0f} -> {:.0f}".format(
                        config, result["motifs"], rerun["motifs"]
                    )
                )
            log_stream.flush()
    print("Motif details: {}".format(log_path))
    return log_path


# --------------------------------------------------------------------------- #
# Demo
# --------------------------------------------------------------------------- #
if __name__ == "__main__":
    # Phi = [(0, 1), (1, 0), (1, -1), (1, 1)]
    Phi = [(0, 1), (1, 0), (1, -1), (1, 1), (1, 2), (1, -2)]

    Rs = [
        # [(0,0)],
        [(0, 0), (1, 0)],
        [(0, 0), (0, 1)],
        [(0, 0), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
    ]

    configurations = [
        {"c_max": 2, "pruning": False, "conn_check": False},
        {"c_max": 2, "pruning": True, "conn_check": False},
        {"c_max": 2, "pruning": True, "conn_check": True},
        {"c_max": 3, "pruning": False, "conn_check": False},
        {"c_max": 3, "pruning": True, "conn_check": False},
        {"c_max": 3, "pruning": True, "conn_check": True},
    ]
    results = [
        generate_motifs(Phi, Rs, logout=False, **configuration)
        for configuration in configurations
    ]
    print(results)
    output_dir = Path(__file__).resolve().parent
    save_results(results, output_dir)
    log_file = output_dir / "plams_motifs.txt"
    if log_file.exists():
        log_file.unlink()

    writelines(log_file,motif_lines)

