"""Cross-lot yaw check: compare the same physical objects seen in nearby frames of different lots.

    python src/cross_lot_yaw.py data                 # pre-label
    python src/cross_lot_yaw.py data --fixed ket-qua # final files (lo<n>_fixed.json when present)

Lots share VF sequences (sSS); frames a few indices apart see the same cars and cyclists at almost
the same place. For every pair of frames from different lots, same sequence, |fII - fJJ| <= --gap:
  1. register the two frames with a 2D translation that matches the most Car centres (< 0.8 m),
  2. skip the pair if fewer than --min-cars cars match,
  3. pair each Car / Cyclist with the nearest same-class box (< 1.0 m) and count yaw agreement
     (< 45 deg) and opposition (> 135 deg).
A lot whose Cyclists oppose every other lot while its Cars agree has a lot-wide L-YAW on Cyclist.
Only label numbers are read (no images); running it costs no review budget.
"""

import argparse
import itertools
import json
import math
from pathlib import Path

import numpy as np

MAX_RANGE = 50.0


def load(data, fixed):
    frames = {}
    for lot_dir in sorted(Path(data).glob("lo*")):
        path = Path(fixed) / f"{lot_dir.name}_fixed.json" if fixed else None
        path = path if path and path.is_file() else lot_dir / "prelabel.json"
        if not path.is_file():
            continue
        for frame, boxes in json.loads(path.read_text(encoding="utf-8"))["frames"].items():
            frames[(lot_dir.name, frame)] = [b for b in boxes if math.hypot(b["x"], b["y"]) <= MAX_RANGE]
    return frames


def yaw_diff_deg(a, b):
    d = abs(a - b) % math.tau
    return math.degrees(min(d, math.tau - d))


def register(a_boxes, b_boxes):
    cars_a = [(b["x"], b["y"]) for b in a_boxes if b["label"] == "Car"]
    cars_b = [(b["x"], b["y"]) for b in b_boxes if b["label"] == "Car"]
    best = (0, 0.0, 0.0)
    for dx in np.arange(-12, 12.01, 0.25):
        for dy in np.arange(-12, 12.01, 0.25):
            n = sum(1 for x, y in cars_a if any(math.hypot(x + dx - u, y + dy - v) < 0.8 for u, v in cars_b))
            if n > best[0]:
                best = (n, float(dx), float(dy))
    return best


def compare(a_boxes, b_boxes, dx, dy):
    out = {"Car": [0, 0], "Cyclist": [0, 0]}
    for a in a_boxes:
        if a["label"] not in out:
            continue
        cands = [b for b in b_boxes if b["label"] == a["label"]
                 and math.hypot(a["x"] + dx - b["x"], a["y"] + dy - b["y"]) < 1.0]
        if not cands:
            continue
        b = min(cands, key=lambda o: math.hypot(a["x"] + dx - o["x"], a["y"] + dy - o["y"]))
        d = yaw_diff_deg(a["yaw"], b["yaw"])
        if d < 45:
            out[a["label"]][0] += 1
        elif d > 135:
            out[a["label"]][1] += 1
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path)
    parser.add_argument("--fixed", type=Path)
    parser.add_argument("--gap", type=int, default=12)
    parser.add_argument("--min-cars", type=int, default=5)
    args = parser.parse_args()
    frames = load(args.data, args.fixed)
    per_lot = {}
    print("frame A ~ frame B | cars_reg | shift | Car cùng/ngược | Cyclist cùng/ngược")
    for (ka, a), (kb, b) in itertools.combinations(sorted(frames.items()), 2):
        if ka[0] == kb[0] or ka[1][:3] != kb[1][:3] or abs(int(ka[1][4:]) - int(kb[1][4:])) > args.gap:
            continue
        n, dx, dy = register(a, b)
        if n < args.min_cars:
            continue
        res = compare(a, b, dx, dy)
        print(f"{ka[0]}:{ka[1]} ~ {kb[0]}:{kb[1]} | {n} | ({dx:+.2f},{dy:+.2f}) | "
              f"{res['Car'][0]}/{res['Car'][1]} | {res['Cyclist'][0]}/{res['Cyclist'][1]}")
        for lot in (ka[0], kb[0]):
            tot = per_lot.setdefault(lot, {"Car": [0, 0], "Cyclist": [0, 0]})
            for cls in tot:
                tot[cls][0] += res[cls][0]
                tot[cls][1] += res[cls][1]
    print("\nTổng theo lô (mọi cặp có lô đó): cùng/ngược")
    for lot, tot in sorted(per_lot.items()):
        print(f"{lot}: Car {tot['Car'][0]}/{tot['Car'][1]} · Cyclist {tot['Cyclist'][0]}/{tot['Cyclist'][1]}")


if __name__ == "__main__":
    main()
