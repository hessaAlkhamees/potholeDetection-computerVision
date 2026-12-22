# Model Card: Pothole Detector (CpE 433)

**Version 1.0 · December 2026 · Hessa Alkhamees and Shorouq Baqer, Kuwait University**

## Summary

YOLOv8n fine-tuned to find potholes in road images. It is trained on close-up pothole photos (Chitholian) and tested on dashcam images from Japan (RDD2022), which is a different camera, country, and road type. It works well on images like its training data (mAP@0.5 0.751) but much worse on the Japan test set (0.163).

- **Task:** input is a road image; output is a box with a confidence score around every pothole (one class: pothole).
- **Users:** a person who checks the detections to decide which roads to inspect. It is a research model, not a safety system.

## Model details

| Item | Value |
|---|---|
| Architecture | YOLOv8n (Ultralytics), starting from COCO-pretrained weights |
| Training | Chitholian train split, 532 images, 1,463 boxes |
| Settings | Up to 50 epochs, image size 640, early stopping with patience 10, seed 0, Ultralytics defaults for everything else |
| Final run | Stopped at epoch 47, best epoch 37 |
| Threshold | Confidence 0.4, chosen on Japan validation (best F1) |
| Weights | `weights/best.pt` (link: https://drive.google.com/file/d/1YjLuJwJW51T3TWA-orMHimHCxqmL-YlU/view?usp=drive_link) |
| Demo | `python app.py` (Gradio, confidence slider 0.05 to 0.9) |

## Intended use

- **Suitable for:** research on daytime pothole detection and dataset shift; suggesting places for a person to look at.
- **Not suitable for:** driver assistance, warning drivers, deciding repairs without a human check, night or wet-road use, or roads very different from the training images.

## Data

See `DATA_CARD.md`. We train on Chitholian only. Japan validation (40 images) is used to choose the model and the threshold. The Japan test set (1,391 images, frozen, SHA-256 of the list `bddfcf5c7203e9a1990129ba55bec24797abbcc75abc82c971be6fe468371c44`) was used once per model.

## Results (frozen Japan test set, threshold 0.4)

| Model | mAP@0.5 [95% CI] | Precision | Recall | F1 | False boxes per pothole-free image |
|---|---|---|---|---|---|
| Classical pipeline | 0.000 [0.000, 0.000] | 0.005 | 0.005 | 0.005 | 1.12 |
| Grounding DINO (zero-shot) | 0.041 [0.035, 0.048] | 0.168 | 0.078 | 0.107 | 0.60 |
| YOLOv8n, 25% of training data | 0.077 [0.070, 0.090] | 0.224 | 0.132 | 0.166 | 0.60 |
| YOLOv8n, 50% of training data | 0.114 [0.100, 0.130] | 0.251 | 0.186 | 0.214 | 0.78 |
| YOLOv8n + pseudo-labels | 0.142 [0.129, 0.162] | 0.304 | 0.212 | 0.250 | 0.78 |
| **YOLOv8n, 100% (final model)** | **0.163 [0.148, 0.182]** | 0.270 | 0.295 | 0.282 | 0.98 |

- Confidence intervals: 500 bootstrap resamples of the test images.
- On Chitholian validation the final model reaches 0.751 mAP@0.5, so the drop under domain shift is large.
- AP@0.5 by size on the test set: small 0.083, medium 0.207, large 0.195.
- The pseudo-label model was trained on the training set plus 131 India images labeled by the milestone model (precision 0.20 and recall 0.03 against hidden labels). It did not beat the final model.

## Known failures

The final model makes 3,290 errors on the test set: 1,520 missed potholes (46%) and 1,770 false alarms (54%).

- Boxes where no pothole is labeled: 1,391 (42.3%). Many are manhole covers, shadows, and dark objects; some are real potholes that were never labeled.
- Missed medium potholes: 894 (27.2%). Missed small: 470 (14.3%). Missed large: 156 (4.7%).
- Badly placed or duplicate boxes: 330 (10.0%).
- False alarms on pothole-free images: 49 (1.5%), almost one wrong box per clean image.

We tried a larger test-time image size (1280 instead of 640) on validation. It was worse (0.086 against 0.132), so we kept 640.

## Limitations

- Each model was trained once, so the intervals only show the effect of choosing the test images, not the variation between training runs.
- One small model with default settings; we did not tune it.
- Only one test domain (Japan). No Kuwaiti images, no night, rain, or dust.
- The test labels are noisy (about 6% doubtful boxes in our check), so the real accuracy is probably a little higher than we measure.
- The model finds only about 30% of the potholes at the chosen threshold.

## Ethics and bias

If a person trusts this model, a missed pothole can stay unrepaired and a false alarm wastes crew time. Roads in less-photographed places are probably under-represented, so performance there is likely worse. Plates and faces are blurred in any image we publish.

## How to reproduce

See `README.md`. Short version: run the notebook `pothole_project_final.ipynb` in order (do not rerun milestone steps 5 and 6), then `python app.py` for the demo.
