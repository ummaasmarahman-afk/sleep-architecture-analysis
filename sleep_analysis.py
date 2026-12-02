"""
Sleep architecture analysis of the Sleep-EDF (Sleep Cassette) dataset.

What this script does:
1. Downloads night 1 for a group of subjects from PhysioNet (through MNE).
2. Turns each hypnogram into one stage label per 30-second epoch.
3. Merges R&K stages 3 and 4 into N3 (AASM style).
4. Calculates sleep measures for each subject.
5. Saves a table (CSV) and figures in the "results" folder.

Run:  python sleep_analysis.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # save figures to files, no window needed
import matplotlib.pyplot as plt

EPOCH_SEC = 30
SUBJECTS = list(range(10))  # subjects 0 to 9, night 1
RESULTS_DIR = Path("results")

# R&K labels in the hypnogram file -> labels used in this project
STAGE_MAP = {
    "Sleep stage W": "W",
    "Sleep stage 1": "N1",
    "Sleep stage 2": "N2",
    "Sleep stage 3": "N3",
    "Sleep stage 4": "N3",
    "Sleep stage R": "REM",
    "Movement time": "MT",
    "Sleep stage ?": "?",
}
SLEEP_STAGES = ["N1", "N2", "N3", "REM"]

# Fixed colors for the four sleep stages (same color for a stage in every figure)
STAGE_COLORS = {"N1": "#257de0", "N2": "#f47230", "N3": "#00b894", "REM": "#f2a600"}
TEXT_COLOR = "#191919"
GRID_COLOR = "#e5e5e5"


# ---------------------------------------------------------------------------
# Loading data
# ---------------------------------------------------------------------------

def download_files(subjects):
    """Download night 1 for each subject. Returns {subject: hypnogram path}."""
    import mne

    # on_missing="raise": stop with an error if a subject's files are not found,
    # so subject numbers and files can never get mixed up
    paths = mne.datasets.sleep_physionet.age.fetch_data(
        subjects=subjects, recording=[1], on_missing="raise"
    )
    if len(paths) != len(subjects):
        raise RuntimeError("Number of downloaded recordings does not match subjects")
    # fetch_data returns [psg, hypnogram] pairs in the same order as subjects
    return {subj: pair[1] for subj, pair in zip(subjects, paths)}


def hypnogram_to_epochs(onsets, descriptions, durations):
    """
    Expand label blocks into one label per 30-second epoch.

    Each block is placed using its onset time, so a gap between two blocks
    cannot shift the later epochs. Epochs not covered by any block are
    labelled "?" (unscored). A warning is printed if gaps are found.
    If two blocks overlap, the function stops with an error, because the stage
    of the shared epochs would be unclear.
    """
    ends = [on + dur for on, dur in zip(onsets, durations)]
    n_total = int(round(max(ends) / EPOCH_SEC))
    labels = np.array(["?"] * n_total, dtype=object)
    n_blocks_on_epoch = np.zeros(n_total, dtype=int)

    for on, desc, dur in zip(onsets, descriptions, durations):
        start = int(round(on / EPOCH_SEC))
        stop = start + int(round(dur / EPOCH_SEC))
        labels[start:stop] = STAGE_MAP.get(desc, "?")
        n_blocks_on_epoch[start:stop] += 1

    n_overlap = int((n_blocks_on_epoch > 1).sum())
    if n_overlap > 0:
        raise ValueError(f"{n_overlap} epochs are covered by more than one label")

    n_gap = int((n_blocks_on_epoch == 0).sum())
    if n_gap > 0:
        print(f"Warning: {n_gap} epochs not covered by any label, set to '?'")
    return labels.astype(str)


def load_hypnogram(hypnogram_path):
    import mne

    annot = mne.read_annotations(hypnogram_path)
    return hypnogram_to_epochs(annot.onset, annot.description, annot.duration)


# ---------------------------------------------------------------------------
# Sleep measures
# ---------------------------------------------------------------------------

def sleep_measures(epochs):
    """
    Calculate sleep measures from one night of epoch labels.

    Sleep-EDF SC recordings are about 20 hours long and the hypnogram file has
    no lights-off / lights-on times. So time in bed is not known. Here the
    night is limited to the Sleep Period Time (SPT): from the first sleep epoch
    (sleep onset) to the last sleep epoch (final awakening).
    Sleep period efficiency here = TST / SPT. It is not the usual clinical
    sleep efficiency (TST / time in bed). It is higher, because it leaves out
    sleep latency and any time in bed after the final awakening.
    """
    is_sleep = np.isin(epochs, SLEEP_STAGES)
    sleep_idx = np.flatnonzero(is_sleep)
    if len(sleep_idx) == 0:
        return None

    onset, end = sleep_idx[0], sleep_idx[-1]
    period = epochs[onset:end + 1]
    to_min = EPOCH_SEC / 60

    tst = np.isin(period, SLEEP_STAGES).sum() * to_min
    spt = len(period) * to_min
    waso = (period == "W").sum() * to_min

    rem_idx = np.flatnonzero(period == "REM")
    rem_latency = rem_idx[0] * to_min if len(rem_idx) else np.nan

    row = {
        "TST_min": tst,
        "SPT_min": spt,
        "WASO_min": waso,
        "sleep_period_efficiency_pct": 100 * tst / spt,
        "REM_latency_min": rem_latency,
    }
    for stage in SLEEP_STAGES:
        minutes = (period == stage).sum() * to_min
        row[f"{stage}_min"] = minutes
        row[f"{stage}_pct_TST"] = 100 * minutes / tst
    return row


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def style_axes(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID_COLOR)
    ax.tick_params(colors=TEXT_COLOR, labelsize=9)
    ax.yaxis.label.set_color(TEXT_COLOR)
    ax.xaxis.label.set_color(TEXT_COLOR)


def plot_hypnogram(epochs, subject, out_path):
    """Hypnogram of the sleep period, with 30 min padding on both sides."""
    is_sleep = np.isin(epochs, SLEEP_STAGES)
    idx = np.flatnonzero(is_sleep)
    pad = int(30 * 60 / EPOCH_SEC)
    start = max(idx[0] - pad, 0)
    stop = min(idx[-1] + pad, len(epochs) - 1)
    window = epochs[start:stop + 1]

    order = ["N3", "N2", "N1", "REM", "W"]  # bottom to top
    level = {s: i for i, s in enumerate(order)}
    y = np.array([level.get(s, np.nan) for s in window], dtype=float)
    hours = np.arange(len(window)) * EPOCH_SEC / 3600

    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.step(hours, y, where="post", color=TEXT_COLOR, linewidth=1)
    # mark REM periods with a thicker colored line
    rem_y = np.where(window == "REM", level["REM"], np.nan)
    ax.step(hours, rem_y, where="post", color=STAGE_COLORS["REM"], linewidth=4)

    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(order)
    ax.set_xlabel("Hours (from 30 min before sleep onset)")
    ax.set_ylabel("Sleep stage")
    ax.set_title(f"Hypnogram, subject {subject}, night 1",
                 loc="center", color=TEXT_COLOR, fontsize=11)
    ax.grid(axis="y", color=GRID_COLOR, linewidth=0.8)
    ax.set_axisbelow(True)
    style_axes(ax)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_stage_percent(df, out_path):
    """Stacked bars: percent of TST in each stage, one bar per subject."""
    fig, ax = plt.subplots(figsize=(10, 4))
    x = np.arange(len(df))
    bottom = np.zeros(len(df))
    for stage in SLEEP_STAGES:
        values = df[f"{stage}_pct_TST"].to_numpy()
        ax.bar(x, values, bottom=bottom, width=0.6, label=stage,
               color=STAGE_COLORS[stage], edgecolor="white", linewidth=2)
        bottom += values

    ax.set_xticks(x)
    ax.set_xticklabels([f"S{s}" for s in df["subject"]])
    ax.set_xlabel("Subject")
    ax.set_ylabel("% of total sleep time")
    ax.set_ylim(0, 100)
    ax.set_title("Sleep stage distribution, night 1",
                 loc="center", color=TEXT_COLOR, fontsize=11)
    ax.legend(ncol=4, frameon=False, loc="upper center",
              bbox_to_anchor=(0.5, -0.18), fontsize=9)
    ax.grid(axis="y", color=GRID_COLOR, linewidth=0.8)
    ax.set_axisbelow(True)
    style_axes(ax)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_efficiency(df, out_path):
    """One bar per subject: sleep period efficiency (TST / SPT)."""
    fig, ax = plt.subplots(figsize=(10, 3.5))
    x = np.arange(len(df))
    values = df["sleep_period_efficiency_pct"].to_numpy()
    ax.bar(x, values, width=0.6, color="#257de0")
    for xi, v in zip(x, values):
        ax.text(xi, v + 1, f"{v:.1f}", ha="center", va="bottom",
                fontsize=8, color=TEXT_COLOR)

    ax.set_xticks(x)
    ax.set_xticklabels([f"S{s}" for s in df["subject"]])
    ax.set_xlabel("Subject")
    ax.set_ylabel("Sleep period efficiency (%)")
    ax.set_ylim(0, 105)
    ax.set_title("Sleep period efficiency (TST / SPT), night 1",
                 loc="center", color=TEXT_COLOR, fontsize=11)
    ax.grid(axis="y", color=GRID_COLOR, linewidth=0.8)
    ax.set_axisbelow(True)
    style_axes(ax)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    RESULTS_DIR.mkdir(exist_ok=True)
    hypno_paths = download_files(SUBJECTS)

    rows = []
    first_subject_epochs = None
    for subject, path in hypno_paths.items():
        epochs = load_hypnogram(path)
        measures = sleep_measures(epochs)
        if measures is None:
            print(f"Subject {subject}: no sleep epochs found, skipped")
            continue
        rows.append({"subject": subject, **measures})
        if first_subject_epochs is None:
            first_subject_epochs = (subject, epochs)
        print(f"Subject {subject}: done")

    df = pd.DataFrame(rows).round(1)
    df.to_csv(RESULTS_DIR / "sleep_measures.csv", index=False)

    subject, epochs = first_subject_epochs
    plot_hypnogram(epochs, subject, RESULTS_DIR / f"hypnogram_subject{subject}.png")
    plot_stage_percent(df, RESULTS_DIR / "stage_distribution.png")
    plot_efficiency(df, RESULTS_DIR / "sleep_period_efficiency.png")

    print("\nSummary (mean and SD across subjects):")
    summary_cols = ["TST_min", "WASO_min", "sleep_period_efficiency_pct",
                    "REM_latency_min"] + [f"{s}_pct_TST" for s in SLEEP_STAGES]
    print(df[summary_cols].agg(["mean", "std"]).round(1).T)
    print(f"\nSaved table and figures in: {RESULTS_DIR.resolve()}")


if __name__ == "__main__":
    main()
