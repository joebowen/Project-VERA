import json
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
SCAN = HERE / "scan"
GRID_FILE = HERE / "grid.json"
MIN_VISIBLE = 0.35
MIN_COVERAGE = 0.35
SEARCH = 48  # pixels the view may have shifted; must stay under half a square


def project(H, pts):
    return cv2.perspectiveTransform(np.float32(pts).reshape(-1, 1, 2), H).reshape(-1, 2)


def inside(pts, shape, margin=0):
    h, w = shape[:2]
    return ((pts[:, 0] >= margin) & (pts[:, 0] < w - margin)
            & (pts[:, 1] >= margin) & (pts[:, 1] < h - margin))


def is_dark(x, y):
    return (x + y) % 2 == 1


def checker_score(gray, H, shifts):
    pts, sign = [], []
    for x in range(8):
        for y in range(8):
            for dx in (0.1, 0.9):
                for dy in (0.1, 0.9):
                    pts.append((x + dx, y + dy))
                    sign.append(-1 if is_dark(x, y) else 1)
    pts, sign = project(H, pts), np.array(sign)
    scores = []
    for shift in shifts:
        p = pts + shift
        ok = inside(p, gray.shape)
        px = p[ok].astype(int)
        values, s = gray[px[:, 1], px[:, 0]].astype(float), sign[ok]
        scores.append(values[s > 0].mean() - values[s < 0].mean())
    return np.array(scores)


def fit_grid(image, H):
    gray = cv2.GaussianBlur(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    steps = range(-SEARCH, SEARCH + 1, 4)
    shifts = np.array([(dx, dy) for dx in steps for dy in steps])
    best = shifts[checker_score(gray, H, shifts).argmax()]
    H = np.array([[1, 0, best[0]], [0, 1, best[1]], [0, 0, 1]], float) @ H

    crossings = np.float32([(x, y) for x in range(1, 8) for y in range(1, 8)])
    for window in (12, 7):
        guess = project(H, crossings)
        ok = inside(guess, gray.shape, window + 3)
        found = cv2.cornerSubPix(gray, guess[ok].reshape(-1, 1, 2).copy(), (window, window), (-1, -1),
                                 (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.01))
        new, mask = cv2.findHomography(crossings[ok], found, cv2.RANSAC, 3)
        if new is None or mask.sum() < 6:
            raise ValueError("could not find the grid")
        H = new
    error = np.linalg.norm(project(H, crossings[ok]) - found.reshape(-1, 2), axis=1)[mask.ravel() > 0]
    return H, {"shift": best.tolist(), "crossings": int(mask.sum()), "error": round(float(error.mean()), 2)}


def load_grids():
    grids = {}
    for view, points in json.loads(GRID_FILE.read_text()).items():
        points = np.float32(points)
        grids[view] = cv2.findHomography(points[:, :2], points[:, 2:])[0]
    return grids


def read_view(image, H):
    lab = cv2.cvtColor(cv2.GaussianBlur(image, (5, 5), 0), cv2.COLOR_BGR2LAB)
    t = np.linspace(0.14, 0.86, 25)
    cell = np.array([(dx, dy) for dx in t for dy in t])
    squares = {}
    for x in range(8):
        for y in range(8):
            if not is_dark(x, y):
                continue
            pts = project(H, cell + (x, y))
            ok = inside(pts, image.shape)
            if ok.mean() < MIN_VISIBLE:
                continue
            px = pts[ok].astype(int)
            colors = lab[px[:, 1], px[:, 0]].astype(float)
            # Dark squares are bluish, pieces are not
            piece = colors[colors[:, 2] > 114]
            coverage = len(piece) / len(colors)
            label = "."
            if coverage > MIN_COVERAGE:
                L, a, _ = np.median(piece, axis=0)
                label = "b" if (a - 131) + (190 - L) / 10 > 0 else "r"
            squares[x, y] = (label, round(coverage, 2), round(float(ok.mean()), 2))
    return squares


def read_board(photos):
    grids, votes, info = load_grids(), {}, {}
    for view, image in photos.items():
        H, info[view] = fit_grid(image, grids[view])
        for square, reading in read_view(image, H).items():
            votes.setdefault(square, []).append(reading)
    board = [["." if not is_dark(x, y) else "?" for x in range(8)] for y in range(8)]
    for (x, y), readings in votes.items():
        weight = {}
        for label, _, visible in readings:
            weight[label] = weight.get(label, 0) + visible
        board[y][x] = max(weight, key=weight.get)
    # Mirrored: the real board has a light square where the game has a dark one
    return [row[::-1] for row in board], votes, info


def match_move(state, seen, max_wrong=2):
    def mismatches(board):
        return sum(seen[r][c] not in ("?", board[r][c].lower()) for r in range(8) for c in range(8))

    ranked = sorted(((mismatches(state.make_move(m).board), m) for m in state.get_legal_moves()),
                    key=lambda pair: pair[0])
    if not ranked or ranked[0][0] > max_wrong or mismatches(state.board) <= ranked[0][0]:
        return None, ranked[0][0] if ranked else None
    best = [m for wrong, m in ranked if wrong == ranked[0][0]]
    if len({str(state.make_move(m).board) for m in best}) > 1:
        return None, ranked[0][0]
    return best[0], ranked[0][0]


def load_photos(folder=SCAN):
    photos = {view: cv2.imread(str(Path(folder) / f"{view}.jpg")) for view in load_grids()}
    missing = [view for view, image in photos.items() if image is None]
    if missing:
        raise SystemExit(f"Missing photos: {missing}. Run Arm/scan.py first.")
    return photos


if __name__ == "__main__":
    board, _, info = read_board(load_photos())
    for view, details in info.items():
        print(view, details)
    print("\nfar side")
    for row in reversed(board):
        print(" ".join(row[::-1]))
    print("arm side")
