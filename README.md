# Sleep Architecture and Continuity Analysis Using the Sleep-EDF Dataset

An exploratory analysis of manually annotated sleep stages from the Sleep-EDF (European Data Format) Sleep Cassette (SC) dataset. The project quantifies sleep architecture and sleep continuity in ten subjects using Python and MNE.

## Objective

To characterize the distribution of sleep stages and compare sleep duration, continuity and rapid eye movement (REM) sleep latency across subjects using existing polysomnography (PSG) hypnogram annotations.

## Dataset

- Source: [Sleep-EDF Expanded, PhysioNet](https://physionet.org/content/sleep-edfx/1.0.0/) (Kemp, 2013; Kemp et al., 2000)
- Subset: Sleep Cassette (SC)
- Recordings: subjects 0-9, first night (`recording=1`)
- Epoch length: 30 seconds
- Data access: MNE-Python's `sleep_physionet.age.fetch_data` (Gramfort et al., 2013)
- Dataset license: Open Data Commons Attribution License v1.0 (ODC-By 1.0)

PhysioNet provides the public data repository used in this project (Goldberger et al., 2000; Pollard et al., 2026). Raw recordings are downloaded by the scripts and are not included in this repository. The analysis uses existing expert-scored annotations, not a model that predicts stages from electroencephalography (EEG) signals.

## Methodology

1. Retrieve PSG and hypnogram files using MNE.
2. Convert annotations into 30-second sleep-stage epochs using their onset times and durations.
3. Combine Rechtschaffen and Kales (R&K) stages 3 and 4 into N3 for a grouping consistent with the American Academy of Sleep Medicine (AASM) stage labels. This is a label mapping, not a complete AASM rescoring.
4. Define the sleep period from the first through the last scored sleep epoch (inclusive).
5. Calculate sleep metrics for each subject and export summary data and figures.

The analysis distinguishes three non-rapid eye movement (NREM) sleep stages: N1 (stage 1, light sleep), N2 (stage 2), and N3 (R&K stages 3 and 4 combined, deep or slow-wave sleep), as well as REM sleep.

*Table 1. Definitions of the sleep architecture and continuity metrics.*

| Metric | Definition |
| --- | --- |
| Total sleep time (TST, min) | Total duration of N1, N2, N3 and REM sleep |
| Sleep period time (SPT, min) | Elapsed duration of the defined sleep period |
| Wake after sleep onset (WASO, min) | Duration of wake-labelled epochs within the sleep period |
| Sleep period efficiency (%) | 100 × TST / SPT |
| REM latency (min) | Elapsed time from the first sleep epoch to the first REM epoch |
| Stage percentage (%) | 100 × duration of a stage / TST |

Movement time (MT) and unscored epochs are not counted as sleep or wake, but are included in elapsed SPT if they occur within the sleep period. Sleep period efficiency is not conventional clinical sleep efficiency (TST / time in bed).

## Results

Descriptive statistics across ten first-night recordings, calculated from the included comma-separated values (CSV) results file (mean ± sample standard deviation, SD):

*Table 2. Descriptive statistics of sleep parameters across 10 subjects (mean ± SD).*

| Parameter | Mean ± SD |
| --- | ---: |
| TST (min) | 407.65 ± 85.64 |
| SPT (min) | 436.25 ± 85.82 |
| WASO (min) | 28.00 ± 29.74 |
| Sleep period efficiency (%) | 93.28 ± 6.58 |
| REM latency (min) | 98.00 ± 49.03 |
| N1 (% TST) | 9.26 ± 3.54 |
| N2 (% TST) | 51.97 ± 10.23 |
| N3 (% TST) | 19.55 ± 12.36 |
| REM (% TST) | 19.22 ± 3.81 |

Values are calculated from the CSV and reported to two decimal places. The script prints one decimal place, so numbers may differ slightly because of rounding. SPT is included in the table from the CSV but is not printed in the script summary.

N2 accounted for the largest mean fraction of sleep. Sleep period efficiency ranged from 80.0% to 99.5%. Subject 8 had the highest WASO (101.5 min) and the lowest sleep period efficiency (80.0%), whereas subject 7 had the lowest WASO (2.0 min) and the highest sleep period efficiency (99.5%). These two recordings show how much sleep continuity can differ between subjects, even within this small sample. These results describe this small subset only and are not population-level estimates.

### Example hypnogram

![Hypnogram for subject 0, night 1](results/hypnogram_subject0.png)

*Figure 1. Sleep stages over time for subject 0 on the first night. REM periods are highlighted in orange.*

### Sleep stage distribution

![Sleep stage distribution across subjects](results/stage_distribution.png)

*Figure 2. Each bar represents one subject. Colours indicate the percentage of total sleep time spent in each stage.*

### Sleep period efficiency

![Sleep period efficiency across subjects](results/sleep_period_efficiency.png)

*Figure 3. Sleep period efficiency (100 × TST / SPT) for each subject on the first night.*

The individual subject metrics are available in [sleep_measures.csv](results/sleep_measures.csv).

## Reproduce the analysis

The analysis used Python 3.13 with MNE 1.13.2, NumPy 2.5.5, pandas 3.1.1 and Matplotlib 3.11.2. These versions are pinned in requirements.txt.

Run the following from a terminal with Python installed:

```bash
git clone https://github.com/ummaasmarahman-afk/sleep-architecture-analysis.git
cd sleep-architecture-analysis
python -m pip install -r requirements.txt
python explore_dataset.py
python sleep_analysis.py
```

The first run requires internet access and downloads approximately 430 MB of recordings if they are not already cached. In the original run, downloading took about 20 minutes; the duration depends on internet speed. The main script saves the CSV and three figures in `results/` and prints descriptive statistics.

## Repository structure

```text
sleep-architecture-analysis/
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── explore_dataset.py
├── sleep_analysis.py
└── results/
    ├── hypnogram_subject0.png
    ├── sleep_measures.csv
    ├── sleep_period_efficiency.png
    └── stage_distribution.png
```

## Limitations and future work

- Only ten subjects and one recording per subject were analyzed.
- The study uses existing sleep-stage annotations rather than direct EEG classification.
- The first-to-last-sleep-epoch interval is an operational estimate of the sleep period, not a measurement of time in bed. Sleep period efficiency can be higher than conventional clinical sleep efficiency because wakefulness before sleep onset and after the final sleep epoch is excluded from its denominator.
- Movement and unscored epochs can cause SPT to exceed TST + WASO. Future work should report these durations explicitly.
- No clinical conclusions or population-level inference are intended.
- Future work could expand the cohort, compare both nights, quantify sleep stage transitions and test the metric calculations against independent reference values.

## What I learned

Working with annotated sleep recordings helped me understand how sleep-stage information can be translated into quantitative physiological measures. While calculating sleep efficiency, I realized that the choice of denominator affects how the results should be interpreted. Comparing individual hypnograms also helped me understand why total sleep duration alone may not adequately describe sleep continuity.

## References

Goldberger, A. L., Amaral, L. A. N., Glass, L., Hausdorff, J. M., Ivanov, P. C., Mark, R. G., Mietus, J. E., Moody, G. B., Peng, C.-K., & Stanley, H. E. (2000). PhysioBank, PhysioToolkit, and PhysioNet: Components of a new research resource for complex physiologic signals. *Circulation, 101*(23), e215–e220. https://doi.org/10.1161/01.CIR.101.23.e215

Gramfort, A., Luessi, M., Larson, E., Engemann, D. A., Strohmeier, D., Brodbeck, C., Goj, R., Jas, M., Brooks, T., Parkkonen, L., & Hämäläinen, M. (2013). MEG and EEG data analysis with MNE-Python. *Frontiers in Neuroscience, 7*, Article 267. https://doi.org/10.3389/fnins.2013.00267

Kemp, B. (2013). *Sleep-EDF database expanded* (Version 1.0.0) [Data set]. PhysioNet. https://doi.org/10.13026/C2X676

Kemp, B., Zwinderman, A. H., Tuk, B., Kamphuisen, H. A. C., & Oberyé, J. J. L. (2000). Analysis of a sleep-dependent neuronal feedback loop: The slow-wave microcontinuity of the EEG. *IEEE Transactions on Biomedical Engineering, 47*(9), 1185–1194. https://doi.org/10.1109/10.867928

Pollard, T., Moody, B. E., Lehman, L.-W. H., Gow, B. J., Fernandes, C., Xie, C., Johnson, A., Mark, R. G., & Heldt, T. (2026). PhysioNet as a global platform for biomedical research. *Nature Health, 1*(8), 792–795. https://doi.org/10.1038/s44360-026-00096-z

**Resources**

- [PhysioNet: Sleep-EDF Database Expanded](https://physionet.org/content/sleep-edfx/1.0.0/)
- [MNE-Python](https://mne.tools/)

## Author and license

Umma Asma Rahman

The project code is released under the [MIT License](LICENSE). The source Sleep-EDF Expanded dataset is distributed separately under the [Open Data Commons Attribution License v1.0 (ODC-By 1.0)](https://opendatacommons.org/licenses/by/1-0/). See the [PhysioNet dataset page](https://physionet.org/content/sleep-edfx/1.0.0/) for attribution requirements. The MIT License for this project does not replace the dataset license.
