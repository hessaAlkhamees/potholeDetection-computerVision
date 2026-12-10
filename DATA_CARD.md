# Data Card: Pothole Detection (CpE 433)

**Version 1.0 · December 6, 2026 · Hessa Alkhamees and Shorouq Baqer, Kuwait University**

**Contents:** [Summary](#summary) · [Motivation](#motivation-and-task) · [Sources](#sources-and-licenses) · [Collection](#collection-process) · [Statistics](#composition-and-statistics) · [Labeling](#labeling) · [Cleaning](#preprocessing-and-cleaning) · [Splits](#splits-and-leakage-control) · [Gaps](#known-gaps-and-biases) · [Ethics](#privacy-consent-and-ethics) · [Use](#intended-use-and-limits) · [Access](#access-and-versioning)

---

## Summary

2,596 road images with 4,979 pothole bounding boxes (single class: pothole), combined from two public datasets, for detecting potholes in road images. Training uses close-up pothole photos (Chitholian); evaluation uses dashcam images from Japan (RDD2022) as an out-of-distribution (OOD) test.

## Motivation and Task

- **Problem:** potholes damage cars and cause accidents, and are often repaired only after drivers report them.
- **Input:** a road image from a phone or dashcam. **Output:** a bounding box with a confidence score around every pothole.
- **Users:** road inspectors and maintenance crews who want to decide which roads to repair first.

## Sources and Licenses

| Source | Version / part used | License | Used for |
|---|---|---|---|
| Chitholian Pothole Dataset (Roboflow Universe, `itech-area/pothole-ndjrq`) | Version 1 (Jul 26, 2025), all 665 images, no augmentation | ODbL v1.0 | Training and in-distribution validation |
| RDD2022 (Arya et al., Figshare) | Japan and India subsets, `train` folders only (the `test` folders have no labels) | CC BY-SA 4.0 | Japan: OOD validation and test. India: unlabeled pseudo-labeling pool |

Only the Japan and India subsets were used because downloads from Colab were blocked; the other countries were not needed.

## Collection Process

No images were collected by the team. Public data were filtered as follows:

- RDD2022: only boxes of class **D40 (pothole)** were kept; crack classes D00, D10, D20 were removed.
- Japan images with at least one pothole → validation/test. Japan images with **no** pothole → pothole-free images for measuring false alarms (they may still contain cracks).
- India images with at least one pothole → pseudo-labeling pool (500 sampled at random).

## Composition and Statistics

| Split | Images | Pothole boxes | Pothole-free images | Small | Medium | Large |
|---|---|---|---|---|---|---|
| Chitholian train | 532 | 1,463 | 0 | 360 | 558 | 545 |
| Chitholian val | 133 | 277 | 0 | 35 | 106 | 136 |
| Japan val | 40 | 51 | 10 | 11 | 33 | 7 |
| Japan test (frozen) | 1,391 | 2,157 | 50 | 615 | 1,304 | 238 |
| Pseudo-label pool (India) | 500 | 1,031 (hidden) | 0 | 94 | 622 | 315 |

Sizes follow the COCO rule (small < 32×32 px, medium < 96×96 px, large otherwise).

- Before splitting: RDD2022 Japan has 1,390 pothole images (2,243 boxes); India has 1,530 (3,187 boxes).
- Resolution: the most common Chitholian size is 720×720 (285 of 665 images), plus smaller images around 400–533×300; RDD2022 Japan and India are 600×600 and 720×720.
- Conditions: daytime only. Chitholian images are mostly close-ups of rough or unpaved roads; Japan images are wide dashcam views of paved city streets, with small, distant potholes.

## Labeling

- No new boxes were drawn; both datasets come with labels.
- A script converts RDD2022 XML (Pascal VOC) labels to YOLO format. Chitholian labels (class name `lubang-jalan-aspal`, Indonesian for "pothole in an asphalt road") are mapped to class 0, `pothole`.
- Pothole-free images get empty label files.
- **Label quality check:** 50 random Japan test images (68 boxes) were reviewed by eye. 4 boxes in 3 images looked wrong (one thin crack, two overlapping boxes on one cracked area, and one flat road area with no visible hole), about 6% of the checked boxes. At least one image (Japan_008698) contains potholes with no box. One pothole-free test image shows only trees through the windshield, with no road visible. The check was done by Shorouq Baqer.

## Preprocessing and Cleaning

- No resizing on disk; YOLO resizes images to 640 px during training.
- Near-duplicate removal with a 64-bit perceptual hash (`imagehash.phash`); two images are near-duplicates if their hashes differ in 5 bits or fewer.
  - Chitholian internal: 0 removed.
  - Japan pothole images internal: 19 removed (near-identical consecutive frames), 1,371 kept.
  - The India pool was not checked internally (pool duplicates cannot leak into the test set).
- Chitholian validation was also used by YOLO to pick the best checkpoint, so its numbers are slightly optimistic. The Japan test set was not used for any choice.

## Splits and Leakage Control

- **Split unit:** dataset and country. Training data (Chitholian) and test data (Japan) come from different datasets; the pool (India) comes from another country. So no physical pothole can appear in both training and test.
- **Cross-dataset check** (requested in the proposal feedback): Chitholian vs. Japan, 0 near-duplicates; Chitholian vs. India pool, 0; Japan vs. India pool, 0.
- Chitholian is split 80/20 at random with seed 42. Japan: 30 pothole + 10 pothole-free images for validation, the rest for test.
- **Frozen test set:** `splits/frozen_test_set.txt` lists each test image with the SHA-256 of the image file. SHA-256 of the list: `bddfcf5c7203e9a1990129ba55bec24797abbcc75abc82c971be6fe468371c44` (frozen December 5, 2026).

## Known Gaps and Biases

- No Kuwaiti images: results on Japanese roads may not transfer to Kuwaiti roads (sand, glare, different asphalt).
- No night, rain, or dust-storm images.
- Size shift: only 11% of Japan test potholes are large, compared with 37% in Chitholian training, so small potholes are likely to be missed.
- Look-alike objects (manhole covers, shadows, road patches) appear in Japan images and may cause false alarms.
- Labeling convention differs between datasets: RDD2022 sometimes labels long cracks with only a slight hollow as potholes, while Chitholian potholes are mostly deep, obvious holes. A model trained on Chitholian may therefore miss these shallow RDD2022 potholes.
- The Japan validation set is small (51 potholes), so validation numbers are noisy.
- Pothole-free test images may contain cracks.

## Privacy, Consent, and Ethics

- Both datasets are public and were collected by their authors; no people were photographed by the team.
- Some images show cars, license plates, and houses. Plates and faces are blurred in any figure we publish; the images themselves are not uploaded to the repository.

## Intended Use and Limits

- **Suitable for:** research on daytime pothole detection and on the effect of dataset shift (close-up photos → dashcam images).
- **Not suitable for:** night-time or wet-road evaluation, or as the only basis for safety-critical decisions.

## Access and Versioning

- Images are **not** in the repository (license and size). To obtain them:
  1. Chitholian: Roboflow Universe → `itech-area/pothole-ndjrq` → version 1 → Download → YOLOv8 → zip. Save to Google Drive as `MyDrive/pothole_project/chitholian.zip`.
  2. RDD2022: download the Figshare zip, copy `RDD2022/Japan.zip` and `RDD2022/India.zip` to `MyDrive/pothole_project/`.
  3. Run `pothole_milestone.ipynb`; it rebuilds the exact splits (seed 42) and the frozen test list.
- This card describes data version 1.0 (December 6, 2026).
