from pathlib import Path

import cv2
from ultralytics import YOLO

model = YOLO(Path(__file__).with_name("VERA_Piece_Detect.pt"))
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

while True:
    ok, frame = cap.read()
    if not ok:
        raise SystemExit("Could not read from the camera")
    result = model(frame, conf=0.5, verbose=False)[0]
    cv2.imshow("VERA model test (q to quit)", result.plot())
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
