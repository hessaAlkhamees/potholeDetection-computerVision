# Pothole Detection on Roads (CpE 433, Fall 2026)

Hessa Alkhamees, Shorouq Baqer — Kuwait University

We detect potholes in road images. A detector is trained on close-up pothole photos (Chitholian dataset) and tested on dashcam images from Japan (RDD2022), a different source, to measure how well it works on roads it has never seen.

- **Input:** a road image. **Output:** a box with a confidence score around every pothole.
- **Baselines:** a classical image-processing pipeline and Grounding DINO (zero-shot).
- **Model:** YOLOv8n fine-tuned with Ultralytics (PyTorch).
- **Beyond-lecture technique (planned):** pseudo-labeling on unlabeled RDD2022 India images.

## Repository contents
| File / folder | What it is |
|---|---|
| `pothole_milestone.ipynb` | Colab notebook: data preparation, splits, frozen test set, baselines, first YOLO run |
| `DATA_CARD.md` | Data card (sources, licenses, statistics, splits, leakage checks, limitations) |
| `splits/frozen_test_set.txt` | Frozen test set: image names with their SHA-256 |
| `splits/frozen_test_set.sha256` | SHA-256 of the frozen test list |
| `splits/*_files.txt` | Image lists for every split |
| `splits/duplicate_report.json` | Near-duplicate check results |
| `results/` | Dataset statistics, example images, baseline results |

Frozen test-set hash: `bddfcf5c7203e9a1990129ba55bec24797abbcc75abc82c971be6fe468371c44`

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
   - Steps 1–5 unzip the data, check for duplicates, and **rebuild the splits exactly from the committed file lists** in `splits/`.
   - Step 6 recomputes the test-set hash and prints **MATCH** if it equals the frozen hash above.
   - Steps 10–12 evaluate the classical baseline, Grounding DINO, and YOLOv8n on the validation sets; step 13 prints the results table.
   - Step 12 reuses trained weights if they are already on Drive; set `RETRAIN = True` to train again.
3. If Colab disconnects, run step 0 again and continue from the step you need.

## Baseline results (validation sets, confidence threshold 0.25)
| Model | Chitholian val mAP@0.5 | Japan val mAP@0.5 | False positives per pothole-free image (Japan) |
|---|---|---|---|
| Classical (trivial) | 0.010 | 0.002 | 1.8 |
| Grounding DINO (zero-shot) | 0.346 | 0.033 | 2.1 |
| YOLOv8n fine-tuned (seed 0) | 0.751 | 0.132 | 1.1 |

## Licenses
- Chitholian Pothole Dataset: ODbL v1.0
- RDD2022: CC BY-SA 4.0
