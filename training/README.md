# Piece detection model

YOLO26n, bounding boxes, two classes: `sand` and `mahogany`.

- **Data:** 61 photos from the five scan positions (`Vision/collect.py`), labeled in Roboflow (`vera-ml` v1). Split 49 train / 10 validation / 2 test.
- **Training:** 300 epochs at 640x640 on Roboflow, about 10 minutes.
- **Validation:** mAP50 99.9%, mAP50-95 97.0%. Found all 80 pieces with no color mix-ups.
- **Confidence to use:** 0.5 for mahogany, 0.3 for sand.
- **Not tested yet:** different lighting. All photos came from one session.

![Training results](training_results.png)
