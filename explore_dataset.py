"""
Week 1: first look at one Sleep-EDF recording.

Downloads one night from the Sleep Cassette (SC) part of Sleep-EDF,
then prints basic facts about the signals and the sleep stage labels.
"""

import mne
import numpy as np

# Download one recording: subject 0, night 1.
# MNE saves the files in its own data folder, so this runs only once.
files = mne.datasets.sleep_physionet.age.fetch_data(subjects=[0], recording=[1])
psg_file, hypnogram_file = files[0]

print("PSG file:", psg_file)
print("Hypnogram file:", hypnogram_file)

# Read the signal file. preload=False means: do not load all the signal
# data into memory yet, only the header information.
raw = mne.io.read_raw_edf(psg_file, preload=False, verbose=False)

print("\n--- Signals ---")
print("Channels:", raw.ch_names)
print("Sampling rate (Hz):", raw.info["sfreq"])
print("Recording length (hours):", round(raw.times[-1] / 3600, 2))

# Read the sleep stage labels. We use the same function as sleep_analysis.py,
# so both scripts count 30-second epochs in exactly the same way.
from sleep_analysis import hypnogram_to_epochs

annotations = mne.read_annotations(hypnogram_file)
epochs = hypnogram_to_epochs(
    annotations.onset, annotations.description, annotations.duration
)

print("\n--- Sleep stage labels ---")
print("Number of label blocks:", len(annotations))
print("Number of 30-second epochs:", len(epochs))

# N3 here means R&K stages 3 and 4 together. MT = movement time.
stages, counts = np.unique(epochs, return_counts=True)
for stage, count in zip(stages, counts):
    print(f"{stage}: {count} epochs ({count * 30 / 60:.0f} min)")
