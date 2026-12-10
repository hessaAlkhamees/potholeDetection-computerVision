# Pothole Detection on Roads

**CpE 433 Computer Vision, Fall 2026 · Kuwait University**
Hessa Alkhamees · Shorouq Baqer

We detect potholes in road images. A detector is trained on close-up pothole photos (Chitholian dataset) and tested on dashcam images from Japan (RDD2022), a different source, to measure how well it works on roads it has never seen.

| | |
|---|---|
| **Input** | a road image |
| **Output** | a box with a confidence score around every pothole |
| **Baselines** | a classical image-processing pipeline and Grounding DINO (zero-shot) |
| **Model** | YOLOv8n fine-tuned with Ultralytics (PyTorch) |
| **Beyond-lecture technique (planned)** | pseudo-labeling on unlabeled RDD2022 India images |

**Contents:** [Repository contents](#repository-contents) · [Reproduce](#how-to-reproduce-the-baseline-results) · [Results](#baseline-results) · [Team](#team-and-contributions) · [Findings](#what-we-found-so-far) · [Problems](#problems-we-ran-into) · [Next steps](#next-steps) · [Licenses](#licenses)

---

## Repository contents

| File / folder | What it is |
|---|---|
| `pothole_milestone.ipynb` | Colab notebook: data preparation, splits, frozen test set, baselines, first YOLO run |
| `DATA_CARD.md` | Data card (sources, licenses, statistics, splits, leakage checks, limitations) |
| `splits/frozen_test_set.txt` | Frozen test set: image names with their SHA-256 |
| `splits/frozen_test_set.sha256` | SHA-256 of the frozen test list |
| `splits/*_files.txt` | Image lists for every split |
| `splits/duplicate_report.json` | Near-duplicate check results |
| `milestone_results.csv`, `milestone_results.json` | Baseline results on the validation sets |
| `dataset_stats.csv`, `example_images.png` | Dataset statistics and the example-images figure |
| `Milestone_Report.pdf` | The milestone report |

**Frozen test-set hash:** `bddfcf5c7203e9a1990129ba55bec24797abbcc75abc82c971be6fe468371c44`

---

## How to reproduce the baseline results

### 1. Get the data (not stored in this repository)

1. **Chitholian:** open https://universe.roboflow.com/itech-area/pothole-ndjrq → version 1 → **Download Dataset** → format **YOLOv8** → **Download zip to computer** (free account needed). Upload it to Google Drive as `MyDrive/pothole_project/chitholian.zip`.
2. **RDD2022:** download the zip from Figshare: https://figshare.com/articles/dataset/RDD2022_-_The_multi-national_Road_Damage_Dataset_released_through_CRDDC_2022/21431547 (12.35 GB; Figshare blocks downloads from Colab, so use a browser). Inside the zip, open the `RDD2022` folder and copy **`Japan.zip`** and **`India.zip`** to `MyDrive/pothole_project/`.

### 2. Put the files in Google Drive

Create the folder `MyDrive/pothole_project/` and put in it:

- `chitholian.zip`, `Japan.zip`, `India.zip` (from step 1)
- the `splits/` folder from this repository (it holds the exact split lists and the frozen test set)

### 3. Run the notebook

1. Open `pothole_milestone.ipynb` in Google Colab and choose **Runtime → Change runtime type → T4 GPU**.
2. Run all cells from top to bottom (about 30–45 minutes; most of it is copying images and Grounding DINO).
   - The first cells unzip the data, remove near-duplicates, build the splits (seed 42), and write the frozen test list and its SHA-256. The printed hash should equal the frozen hash above.
   - The "Build the splits" cell deletes and rebuilds the data folder, so do not run it again once the splits are committed.
   - The next cells compute the dataset statistics and example images, then evaluate the classical baseline, Grounding DINO, and YOLOv8n on the validation sets.
   - The last cells write the results table to `milestone_results.csv`. The YOLOv8n training cell trains from scratch each run (about 9 minutes on a T4).
3. If Colab disconnects, run the setup cells again (mount Drive, install libraries, define the folders and the evaluation function) before continuing.

---

## Baseline results

Validation sets only. mAP@0.5 does not depend on a threshold; false positives are counted at confidence threshold 0.25.

| Model | Chitholian val mAP@0.5 | Japan val mAP@0.5 | False positives per pothole-free image (Japan) |
|---|---|---|---|
| Classical (trivial) | 0.010 | 0.002 | 1.8 |
| Grounding DINO (zero-shot) | 0.346 | 0.033 | 2.1 |
| YOLOv8n fine-tuned (seed 0) | **0.751** | **0.132** | **1.1** |

---

## Team and contributions

- **Hessa Alkhamees:** data download, splits, baselines and evaluation.
- **Shorouq Baqer:** label check, repository setup and review and YOLOv8n training.
- Both worked on README, data card review, code walkthrough and report and can explain every part of the code.

## What we found so far

- YOLOv8n reaches 0.751 mAP@0.5 on Chitholian validation but only 0.132 on Japan validation. The model works well on the data it was trained on and much worse on roads from another country.
- The classical pipeline is close to zero on both sets.
- Grounding DINO works without training (0.346 on Chitholian) but draws more false boxes on pothole-free Japan images (2.1 per image) than YOLOv8n (1.1).
- These are single-seed results on small validation sets (Japan val has only 51 potholes), so we treat them as a first look, not final numbers.

## Problems we ran into

- Figshare blocks downloads from Colab (403), so we downloaded RDD2022 in a browser and uploaded the Japan and India zips to Google Drive.
- Because of this we only used the Japan and India subsets.
- Colab sessions disconnect, so the setup cell must be run again after a restart.

## Next steps

Pseudo-labeling on the India pool, 3 seeds with confidence intervals, one final evaluation on the frozen Japan test set, failure analysis, and a demo.

## Licenses

- Chitholian Pothole Dataset: ODbL v1.0
- RDD2022: CC BY-SA 4.0
