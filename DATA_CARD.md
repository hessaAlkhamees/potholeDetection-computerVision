# Data Card: Pothole Detection (CpE 433)

**Version 1.0 · December 2026 · Hessa Alkhamees and Shorouq Baqer, Kuwait University**

## Summary

2,596 road images with 4,979 pothole boxes (one class: pothole), made from two public datasets. We train on close-up pothole photos (Chitholian) and test on dashcam images from Japan (RDD2022), which is a different source (out-of-distribution test).

- **Task:** input is a road image; output is a box with a confidence score around every pothole.
- **Users:** road inspectors and maintenance crews who decide which roads to repair first.

## Sources and licenses

| Source | Part used | License | Used for |
|---|---|---|---|
| Chitholian Pothole Dataset (Roboflow Universe, `itech-area/pothole-ndjrq`) | Version 1, all 665 images, no augmentation | ODbL v1.0 | Training and in-distribution validation |
| RDD2022 (Arya et al., Figshare) | Japan and India subsets, `train` folders only | CC BY-SA 4.0 | Japan: OOD validation and test. India: unlabeled pool for pseudo-labeling |

We collected no images ourselves. From RDD2022 we kept only the pothole class (D40) and removed the crack classes (D00, D10, D20). We used only Japan and India because downloads from Colab were blocked.

## Statistics

| Split | Images | Pothole boxes | Pothole-free images | Small | Medium | Large |
|---|---|---|---|---|---|---|
| Chitholian train | 532 | 1,463 | 0 | 360 | 558 | 545 |
| Chitholian val | 133 | 277 | 0 | 35 | 106 | 136 |
| Japan val | 40 | 51 | 10 | 11 | 33 | 7 |
| Japan test (frozen) | 1,391 | 2,157 | 50 | 615 | 1,304 | 238 |
| Pseudo-label pool (India) | 500 | 1,031 (hidden) | 0 | 94 | 622 | 315 |

Sizes use the COCO rule (small < 32×32 px, medium < 96×96 px, large otherwise). All images are daytime. Chitholian images are mostly close-ups of rough roads; Japan images are wide dashcam views with small, distant potholes.

## Labeling

- We drew no new boxes. RDD2022 XML labels were converted to YOLO format, and Chitholian labels were mapped to one class, `pothole`. Pothole-free images get empty label files.
- **Label check:** we looked at 50 random Japan test images (68 boxes). 4 boxes in 3 images looked wrong (a thin crack, two overlapping boxes on one cracked area, and a flat road area with no hole), about 6% of the checked boxes. Some images (for example Japan_008698) contain potholes with no box.

## Cleaning and splits

- **Near-duplicates:** removed with a 64-bit perceptual hash (pHash); two images are duplicates if their hashes differ in 5 bits or fewer. Chitholian: 0 removed. Japan pothole images: 19 removed.
- **Cross-dataset check:** Chitholian vs. Japan, 0 duplicates; Chitholian vs. India pool, 0; Japan vs. India pool, 0.
- **Splits (seed 42):** Chitholian 80/20 train/val. Japan: 30 pothole + 10 pothole-free images for validation, the rest for test. Training, test, and pool come from different datasets or countries, so the same pothole cannot be in both training and test.
- **Frozen test set:** `splits/frozen_test_set.txt` lists each test image with the SHA-256 of the image file. SHA-256 of the list:
  `bddfcf5c7203e9a1990129ba55bec24797abbcc75abc82c971be6fe468371c44`
- Nothing is tuned on the test set. YOLO used Chitholian validation to pick its best checkpoint, so Chitholian validation numbers are slightly optimistic.

## Known gaps

- No Kuwaiti images, so results may not transfer to Kuwaiti roads (sand, glare, different asphalt). No night, rain, or dust-storm images.
- Only 11% of Japan test potholes are large, compared with 37% in Chitholian training, so small potholes are likely to be missed.
- The two datasets label potholes differently: RDD2022 sometimes marks long cracks with a slight hollow as potholes, while Chitholian potholes are mostly deep, obvious holes.
- The Japan validation set is small (51 potholes), so validation numbers are noisy.

## Privacy and use

- Both datasets are public and we photographed no one. Some images show cars, plates, and houses. Plates and faces are blurred in any figure we publish, and the images themselves are not in the repository.
- **Suitable for:** research on daytime pothole detection and dataset shift. **Not suitable for:** night or wet-road evaluation, or as the only basis for safety-critical decisions.

## Getting the data

Images are not in the repository (license and size).

1. **Chitholian:** Roboflow Universe → `itech-area/pothole-ndjrq` → version 1 → Download → YOLOv8 → zip. Save as `MyDrive/pothole_project/chitholian.zip`.
2. **RDD2022:** download the Figshare zip and copy `RDD2022/Japan.zip` and `RDD2022/India.zip` to `MyDrive/pothole_project/`.
3. The exact split lists are in `splits/*_files.txt`. Run `pothole_milestone.ipynb` except steps 5 and 6, which were run once at the milestone.
