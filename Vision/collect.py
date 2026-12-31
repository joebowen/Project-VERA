# c = capture, n = next position, q = quit
import json
import re
import sys
import time
from pathlib import Path

import cv2

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Arm"))
from scan import MOVE_MS, TOLERANCE, VIEWS, VIEWS_FILE, connect, move, open_camera, read_angles

DATA = HERE / "train_data"
WINDOW = "VERA collect"
WARN_S = 2
SETTLE_S = 1
CAPTURE_GAP = 0.5
GREEN, RED = (0, 200, 0), (0, 0, 255)


def next_round():
    rounds = [int(m[1]) for f in DATA.glob("round*.jpg") if (m := re.match(r"round(\d+)_", f.name))]
    return max(rounds, default=0) + 1


def show(cap, lines, color):
    ok, frame = cap.read()
    if not ok:
        raise SystemExit("Failed to read frame")
    shown = frame.copy()
    for i, line in enumerate(lines):
        cv2.putText(shown, line, (8, 26 + 26 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2)
    cv2.imshow(WINDOW, shown)
    return frame, cv2.waitKey(1) & 0xFF


def show_for(cap, seconds, lines):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        _, key = show(cap, lines, RED)
        if key == ord("q"):
            raise SystemExit("Quit. The arm may still finish its move, and stays locked.")


def go_to(arm, cap, name, pose):
    label = name.replace("_", " ")
    show_for(cap, WARN_S, ["HANDS OUT", f"about to move to {label}"])
    move(arm, pose, MOVE_MS)
    show_for(cap, MOVE_MS / 1000 + SETTLE_S, ["MOVING - HANDS OUT", label])
    actual = read_angles(arm)
    if any(abs(a - p) > TOLERANCE for a, p in zip(actual, pose)):
        raise SystemExit(f"{name}: wanted {pose}, got {actual}. Stopping; the arm is still locked.")


def capture_here(cap, round_no, name, position):
    count, last = 0, 0
    while True:
        frame, key = show(cap, [f"READY {position}/{len(VIEWS)} {name.replace('_', ' ')}: {count} saved",
                                "c = capture   n = next   q = quit"], GREEN)
        if key == ord("c") and time.monotonic() - last > CAPTURE_GAP:
            path = DATA / f"round{round_no:02d}_{name}_{count + 1:02d}.jpg"
            if not cv2.imwrite(str(path), frame):
                raise SystemExit(f"Could not save {path}")
            count, last = count + 1, time.monotonic()
            print(f"saved {path.name}")
        elif key in (ord("n"), ord("q")):
            return count, key == ord("n")


def main():
    poses = json.loads(VIEWS_FILE.read_text())
    DATA.mkdir(parents=True, exist_ok=True)
    round_no, total = next_round(), 0
    arm = connect()
    cap = open_camera()
    input(f"Round {round_no}. Hold the arm, clear the space around it, then press Enter to start... ")
    start = read_angles(arm)
    arm.Arm_serial_set_torque(1)
    move(arm, start, 1000)  # hold where it is before going anywhere
    time.sleep(1.5)

    try:
        for position, name in enumerate(VIEWS, start=1):
            go_to(arm, cap, name, poses[name])
            count, go_on = capture_here(cap, round_no, name, position)
            total += count
            if not go_on:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
    print(f"Round {round_no}: {total} photos in {DATA}. The arm is still locked.")


if __name__ == "__main__":
    main()
