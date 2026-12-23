# Pothole Detection on Roads

**CpE 433 Computer Vision, Fall 2026 · Kuwait University**
Hessa Alkhamees · Shorouq Baqer

We detect potholes in road images. A detector is trained on close-up pothole photos (Chitholian dataset) and tested on dashcam images from Japan (RDD2022), a different source, to measure how much accuracy is lost on roads it has never seen.

| | |
|---|---|
| **Input** | a road image |
| **Output** | a box with a confidence score around every pothole |
| **Baselines** | a classical image-processing pipeline and Grounding DINO (zero-shot) |
| **Model** | YOLOv8n fine-tuned with Ultralytics (PyTorch) |
| **Beyond-lecture technique** | pseudo-labeling on 500 unlabeled RDD2022 India images |
| **Ablations** | training-data size (25%, 50%, 100%) and pseudo-labels on/off |
| **Final result** | 0.163 mAP@0.5 on the frozen Japan test set, 95% CI [0.148, 0.182] |

**Contents:** [Repository contents](#repository-contents) · [Setup](#setup) · [Reproduce the results table](#reproduce-the-results-table) · [Run the demo](#run-the-demo) · [Results](#results) · [Weights](#weights) · [Team](#team-and-contributions) · [Licenses](#licenses)

---

## Repository contents

| File / folder | What it is |
|---|---|
| `pothole_project_final.ipynb` | Colab notebook: data preparation, splits, frozen test set, baselines, YOLOv8n training, ablations, pseudo-labeling, test evaluation with bootstrap CIs, AP by size, failure analysis, the attempted fix, the demo |
| `app.py` | Gradio demo (upload a road photo, move the confidence slider) |
| `requirements.txt` | Pinned library versions |
| `DATA_CARD.md` | Data card (sources, licenses, statistics, splits, leakage checks, limitations) |
| `MODEL_CARD.md` | Model card (intended use, results, failures, limitations) |
| `splits/frozen_test_set.txt` | Frozen test set: image names with their SHA-256 |
| `splits/frozen_test_set.sha256` | SHA-256 of the frozen test list |
| `splits/*_files.txt` | Image lists for every split |
| `splits/duplicate_report.json` | Near-duplicate check results |
| `final_test_results_all.csv` | The final results table (frozen test set) |
| `milestone_results.csv`, `milestone_results.json` | Baseline results on the validation sets (milestone) |
| `dataset_stats.csv`, `example_images.png`, `failure_examples.png` | Dataset statistics and figures |
| `Final_Report.pdf`, `Milestone_Report.pdf` | The reports |

**Frozen test-set hash:** `bddfcf5c7203e9a1990129ba55bec24797abbcc75abc82c971be6fe468371c44`

**Seeds:** data splits use seed 42; every training run uses seed 0.

---

## Setup

1. **Get the data** (not stored in this repository, see `DATA_CARD.md`):
   - **Chitholian:** https://universe.roboflow.com/itech-area/pothole-ndjrq → version 1 → Download Dataset → format **YOLOv8** → zip. Save it in Google Drive as `MyDrive/pothole_project/chitholian.zip`.
   - **RDD2022:** download the zip from Figshare (https://figshare.com/articles/dataset/RDD2022_-_The_multi-national_Road_Damage_Dataset_released_through_CRDDC_2022/21431547, 12.35 GB; Figshare blocks Colab, so use a browser). Copy `RDD2022/Japan.zip` and `RDD2022/India.zip` to `MyDrive/pothole_project/`.
2. Put the `splits/` folder and `app.py` of this repository in `MyDrive/pothole_project/` too.
3. Open `pothole_project_final.ipynb` in Google Colab and choose **Runtime → Change runtime type → T4 GPU**.
4. Install the pinned libraries (the first cell of the notebook does this):
   ```
   pip install -r requirements.txt
   ```

## Reproduce the results table

Run the cells **one by one from top to bottom**. Do not use "Run all".

- **Do not run milestone steps 5 and 6 again.** They delete and rebuild the data folder. The splits are already committed, so you only need the cells that unzip the data and check that the printed SHA-256 equals the frozen hash above.
- Training skips a model if its `done.txt` file already exists in Drive. Training times on a T4: 25% data about 3.7 min, 50% about 6.1 min, 100% about 9 min, 100% + pseudo-labels about 12.1 min.
- The frozen test set is used **once per model**. Predictions are cached in `test_preds/` as pickle files, so rerunning the cell gives identical numbers.
- The cell "Final test results" prints and saves the table below (`final_test_results_all.csv`). The following cells give AP by size, the error counts, and the failure examples.

If Colab disconnects, rerun the setup cells (mount Drive, install libraries, define folders and functions) before continuing.

## Run the demo

In Colab, the last cells of the notebook copy the final model to `weights/best.pt` and start the demo with a public link. To run it yourself:

```
pip install -r requirements.txt
python app.py
```

Then open the printed link, upload a road photo, and set the confidence slider (default 0.25; lower gives more boxes, higher gives fewer). The demo looks for the weights in `weights/best.pt` (set another path with the environment variable `WEIGHTS`).

---

## Results

Frozen Japan test set (1,391 images), confidence threshold 0.4 (chosen on Japan validation), 95% bootstrap CI from 500 resamples of the test images.

| Model | mAP@0.5 [95% CI] | Precision | Recall | F1 | False boxes per pothole-free image |
|---|---|---|---|---|---|
| Classical pipeline | 0.000 [0.000, 0.000] | 0.005 | 0.005 | 0.005 | 1.12 |
| Grounding DINO (zero-shot) | 0.041 [0.035, 0.048] | 0.168 | 0.078 | 0.107 | 0.60 |
| YOLOv8n, 25% of training data | 0.077 [0.070, 0.090] | 0.224 | 0.132 | 0.166 | 0.60 |
| YOLOv8n, 50% of training data | 0.114 [0.100, 0.130] | 0.251 | 0.186 | 0.214 | 0.78 |
| YOLOv8n + pseudo-labels | 0.142 [0.129, 0.162] | 0.304 | 0.212 | 0.250 | 0.78 |
| **YOLOv8n, 100% (final model)** | **0.163 [0.148, 0.182]** | 0.270 | 0.295 | 0.282 | 0.98 |

- The same model gets 0.751 mAP@0.5 on Chitholian validation, so the drop under domain shift is large.
- AP@0.5 by size on the test set: small 0.083, medium 0.207, large 0.195.
- Pseudo-labels (131 India images, precision 0.20 and recall 0.03 against hidden labels) did not help (0.142 against 0.163).
- Failure analysis: 3,290 errors (1,520 misses and 1,770 false alarms); the biggest group is boxes where no pothole is labeled (42.3%).
- Attempted fix: test-time image size 1280 gave 0.086 against 0.132 for 640 on Japan validation, so we kept 640.

## Weights

The final model (`full_seed0`, YOLOv8n) is in `weights/best.pt`. Download link: **https://drive.google.com/file/d/1ghPOfT-pfY8EGyS4zD0xFLy6P_HgirBt/view?usp=sharing**

---

## Team and contributions

- **Hessa Alkhamees:** data download, splits and frozen test set, baselines, evaluation function, README and data card, milestone report  ,pseudo-labeling, data, final test evaluation, report failure analysis ,method ,conclusion.
Shorouq Baqer: label check, repository setup and review, YOLOv8n training, data card review final ablation, failure analysis, Gradio demo, report abstract ,introduction, ethics ,bias and experiment.

- **Shorouq Baqer:** label check, repository setup and review, YOLOv8n training, data card review final ablation, failure analysis, Gradio demo, report abstract ,introduction, ethics ,bias and experiment.

---

## Licenses

- Chitholian Pothole Dataset: ODbL v1.0
- RDD2022: CC BY-SA 4.0
