# usage: python Arm/scan.py [--auto | --check]   (no flag = guide the arm by hand)
import json
import sys
import time
from pathlib import Path

import cv2
import serial
from serial.tools import list_ports
from Arm_Lib import Arm_Device

CAMERA = 0
OUT = Path(__file__).resolve().parent.parent / "Vision" / "scan"
MOVE_MS = 3000
TOLERANCE = 4

VIEWS = ["bottom_right", "bottom_left", "center", "top_left", "top_right"]
VIEWS_FILE = Path(__file__).resolve().parent / "scan_views.json"


def connect():
    ports = [p.device for p in list_ports.comports() if p.vid == 0x1A86]
    if len(ports) != 1:
        raise SystemExit(f"Expected one arm, found: {ports}")
    # Open with the reset lines off, so connecting doesn't reset the arm's board
    real = serial.Serial

    def quiet(port, baud, timeout):
        s = real()
        s.port, s.baudrate, s.timeout = port, baud, 0.05
        s.dtr = s.rts = False
        s.open()
        return s

    serial.Serial = quiet
    try:
        return Arm_Device(com=ports[0])
    finally:
        serial.Serial = real


def read_angles(arm):
    angles = []
    for servo in range(1, 6):
        for _ in range(10):
            arm.id = arm.servo_H = arm.servo_L = 0
            arm.ser.reset_input_buffer()
            arm.Arm_serial_servo_read(servo)
            raw = arm.servo_H * 256 + arm.servo_L
            if arm.id == servo + 0x30 and raw:
                break
        else:
            raise SystemExit(f"No reply from servo {servo}")
        deg = 270 * (raw - 380) / 3320 if servo == 5 else 180 * (raw - 900) / 2200
        angles.append(round(180 - deg if servo in (2, 3, 4) else deg, 1))
    return angles


def move(arm, pose, ms):
    for servo, angle in enumerate(pose, start=1):
        arm.Arm_serial_servo_write(servo, angle, ms)


def open_camera():
    cap = cv2.VideoCapture(CAMERA, cv2.CAP_DSHOW)
    if not cap.isOpened():
        raise SystemExit("Could not open the camera. Close any other camera window.")
    OUT.mkdir(parents=True, exist_ok=True)
    return cap


def fresh_frame(cap):
    for _ in range(10):
        ok, frame = cap.read()
    if not ok:
        raise SystemExit("Failed to read frame")
    return frame


def teach(arm):
    cap = open_camera()
    input("Hold the arm (it will go limp), then press Enter... ")
    arm.Arm_serial_set_torque(0)

    views, photos, message = {}, {}, ""
    while len(views) < len(VIEWS):
        name = VIEWS[len(views)]
        ok, frame = cap.read()
        if not ok:
            raise SystemExit("Failed to read frame")
        shown = frame.copy()
        text = f"{len(views) + 1}/{len(VIEWS)} {name.replace('_', ' ')}: SPACE = save, b = back, q = quit"
        cv2.putText(shown, text, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        cv2.putText(shown, message, (8, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        cv2.imshow("VERA scan", shown)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            raise SystemExit("Quit. Nothing was saved.")
        if key == ord("b") and views:
            last = VIEWS[len(views) - 1]
            del views[last], photos[last]
            message = f"redo {last.replace('_', ' ')}"
        if key == ord(" "):
            before = read_angles(arm)
            photo = fresh_frame(cap)
            after = read_angles(arm)
            if any(abs(x - y) > 1 for x, y in zip(before, after)):
                message = "arm was moving, hold still and try again"
                continue
            views[name], photos[name] = after, photo
            message = f"saved {name.replace('_', ' ')}"
            print(f"{name}: {after}")

    cap.release()
    cv2.destroyAllWindows()
    for name, photo in photos.items():
        cv2.imwrite(str(OUT / f"{name}.jpg"), photo)
    VIEWS_FILE.write_text(json.dumps(views, indent=2) + "\n")
    print(f"Saved {len(VIEWS)} photos to {OUT} and the angles to {VIEWS_FILE}. The arm is still limp.")


def auto(arm):
    if not VIEWS_FILE.exists():
        raise SystemExit("No saved views yet. Run without --auto first.")
    views = json.loads(VIEWS_FILE.read_text())
    cap = open_camera()
    input("Hold the arm, clear the space around it, then press Enter to start... ")
    start = read_angles(arm)
    arm.Arm_serial_set_torque(1)
    move(arm, start, 1000)  # hold where it is before going anywhere
    time.sleep(1.5)

    for name in VIEWS:
        pose = views[name]
        move(arm, pose, MOVE_MS)
        time.sleep(MOVE_MS / 1000 + 1)
        actual = read_angles(arm)
        print(f"{name}: wanted {pose}, got {actual}")
        if any(abs(a - p) > TOLERANCE for a, p in zip(actual, pose)):
            raise SystemExit("A joint did not get there. Stopping; the arm is still locked.")
        cv2.imwrite(str(OUT / f"{name}.jpg"), fresh_frame(cap))

    cap.release()
    print(f"Saved {len(VIEWS)} photos to {OUT}. The arm is still locked.")


def main():
    arm = connect()
    if "--check" in sys.argv:
        print("current:", read_angles(arm))
    elif "--auto" in sys.argv:
        auto(arm)
    else:
        teach(arm)


if __name__ == "__main__":
    main()
