"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


def yaw_diff(a, b):
    d = abs(a - b) % math.tau
    return min(d, math.tau - d)


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def batch_rule_base(lot, ctx):
    """Median box base and ground offset (base - ctx.ground_z) per class -> L-Z."""
    evidence, flag = {}, False
    for cls, ref in REF_BASE.items():
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 5:
            continue
        k = cls.lower()
        med_base = round(statistics.median(base(b) for b in grp), 3)
        evidence[f"median_base_{k}"] = med_base
        evidence[f"n_{k}"] = len(grp)
        dz_vals = [base(b) - gz for b in grp if (gz := ctx.ground_z(b)) is not None]
        if len(dz_vals) >= 5:
            med_dz = round(statistics.median(dz_vals), 3)
            e2_rate = round(sum(abs(d) > 0.3 for d in dz_vals) / len(dz_vals), 3)
            evidence[f"median_dz_{k}"] = med_dz
            evidence[f"e2_rate_{k}"] = e2_rate
            if len(dz_vals) >= 12 and abs(med_dz) > 0.25 and e2_rate >= 0.50:
                flag = True
                evidence[f"ref_{k}"] = ref
        elif len(grp) >= 12 and abs(med_base - ref) > 0.25:
            flag = True
            evidence[f"ref_{k}"] = ref
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """Median (l, w, h), Table 4.3 pass rate and E3 rate per class -> L-SIZE."""
    evidence, flag = {}, False
    for cls, bounds in SIZES.items():
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 12:
            continue
        k = cls.lower()
        med_l = round(statistics.median(b["l"] for b in grp), 3)
        med_w = round(statistics.median(b["w"] for b in grp), 3)
        med_h = round(statistics.median(b["h"] for b in grp), 3)
        in_43 = round(sum(all(lo <= b[c] <= hi for c, (lo, hi) in zip("lwh", bounds)) for b in grp) / len(grp), 3)
        e3_rate = round(sum(bool(rule_size(b, ctx)) for b in grp) / len(grp), 3)
        evidence[f"n_{k}"] = len(grp)
        evidence[f"median_lwh_{k}"] = [med_l, med_w, med_h]
        evidence[f"in_table_4_3_{k}"] = in_43
        evidence[f"e3_rate_{k}"] = e3_rate
        out_med = any(not lo <= med <= hi for med, (lo, hi) in zip((med_l, med_w, med_h), bounds))
        if in_43 < 0.25 or e3_rate > 0.30 or out_med:
            flag = True
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def batch_rule_xy(lot, ctx):
    """Center offset between box and ctx.points_in, plus XY shift point-gain check -> L-XY."""
    shifts = [(sx, sy) for sx in (-1.0, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0)
              for sy in (-1.0, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0)]
    evidence, flag = {}, False
    for cls in SIZES:
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 12:
            continue
        k = cls.lower()
        dx_vals, dy_vals, e6_cnt = [], [], 0
        cached = []
        for b in grp:
            pts = ctx.points_in(b)
            if len(pts) < 5:
                e6_cnt += 1
            else:
                dx_vals.append(float(np.median(pts[:, 0]) - b["x"]))
                dy_vals.append(float(np.median(pts[:, 1]) - b["y"]))
            all_pts = ctx.points(b["frame"])
            reach = math.hypot(b["l"] / 2, b["w"] / 2) + 1.5
            dx = all_pts[:, 0] - b["x"]
            dy = all_pts[:, 1] - b["y"]
            sub = (np.abs(dx) <= reach) & (np.abs(dy) <= reach) & (np.abs(all_pts[:, 2] - b["z"]) <= b["h"] / 2)
            cached.append((dx[sub], dy[sub], math.cos(b["yaw"]), math.sin(b["yaw"]), b["l"] / 2, b["w"] / 2))

        pts_0 = 0
        best_pts, best_shift = -1, (0.0, 0.0)
        for sx, sy in shifts:
            cnt = 0
            for dx, dy, c, s, hl, hw in cached:
                rx, ry = dx - sx, dy - sy
                cnt += int(np.count_nonzero((np.abs(c * rx + s * ry) <= hl) & (np.abs(-s * rx + c * ry) <= hw)))
            if sx == 0.0 and sy == 0.0:
                pts_0 = cnt
            if cnt > best_pts:
                best_pts, best_shift = cnt, (sx, sy)

        gain = round((best_pts - pts_0) / max(pts_0, 1), 3)
        evidence[f"n_{k}"] = len(grp)
        evidence[f"e6_rate_{k}"] = round(e6_cnt / len(grp), 3)
        if dx_vals:
            evidence[f"median_offset_xy_{k}"] = [round(statistics.median(dx_vals), 3),
                                                 round(statistics.median(dy_vals), 3)]
        evidence[f"best_shift_xy_{k}"] = list(best_shift)
        evidence[f"shift_gain_{k}"] = gain
        if gain >= 0.25 and math.hypot(*best_shift) >= 0.25:
            flag = True
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """Share of Cyclists oriented > 135 deg from nearest Car within 8 m -> clue for L-YAW."""
    opp, total = 0, 0
    for b in lot:
        if b["label"] != "Cyclist":
            continue
        cars = [o for o in ctx.neighbors(b, 8.0) if o["label"] == "Car"]
        if not cars:
            continue
        nearest = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
        total += 1
        if yaw_diff(b["yaw"], nearest["yaw"]) > math.radians(135):
            opp += 1
    ratio = round(opp / total, 3) if total else 0.0
    flag = total >= 10 and ratio >= 0.35
    evidence = {"cyclist_opp_vs_car_8m": opp, "cyclist_with_car_8m": total, "opp_ratio": ratio}
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes, ctx=None):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        if ctx is not None:
            dz_vals = [base(b) - gz for b in group if (gz := ctx.ground_z(b)) is not None]
            med_dz = round(statistics.median(dz_vals), 2) if dz_vals else "-"
            e2 = round(sum(abs(d) > 0.3 for d in dz_vals) / len(dz_vals), 2) if dz_vals else "-"
            e3 = round(sum(bool(rule_size(b, ctx)) for b in group) / len(group), 2)
            e6 = round(sum(bool(rule_points(b, ctx)) for b in group) / len(group), 2)
        else:
            med_dz = e2 = e3 = e6 = "-"
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2),
                     med_dz, e2, e3, e6))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries = []
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": {}}])
        table.extend(class_table(name, boxes, ctx))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base | med_dz | E2 | E3 | E6")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
