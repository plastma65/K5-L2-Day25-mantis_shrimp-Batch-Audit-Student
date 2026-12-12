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
# Points inside a footprint needed before its 10th percentile is used as a floor.
FLOOR_MIN_POINTS = 30


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes, fixed_dir=None):
        self.lot_dir = Path(lot_dir)
        self.fixed_dir = Path(fixed_dir) if fixed_dir else None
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

    def footprint_floor(self, box, min_pts=FLOOR_MIN_POINTS):
        """10th percentile z of the points inside the footprint, ignoring z entirely.

        A lifted box would hide the road underneath itself if we filtered by z, so this window only uses
        the outline: the road and the feet of the object stay visible whatever the box z says.
        """
        pts, u, v = self.footprint(box)
        z = pts[(u <= box["l"] / 2) & (v <= box["w"] / 2), 2]
        return float(np.percentile(z, 10)) if len(z) >= min_pts else None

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


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

# A class counts only when the lot has at least this many boxes of it (audit_plan.md, "đủ box").
MIN_BOXES = 8
# audit_plan.md 5 (thay đổi 03:10): L-Z needs BOTH a shift from REF_BASE and a shift from the ground.
Z_REF, Z_GROUND = 0.25, 0.30
# ...and the base must also sit off the floor of the point cloud under the footprint, compared with the
# other lots. The floor is an absolute p10, so it moves with the class: only the peer comparison separates
# a clean lot (-0.08…-0.28 m here) from lo6 before its fix (+0.12…+0.18 m).
Z_FLOOR = 0.30
# L-SIZE: a side off by more than this share of the other lots, and few boxes inside Table 4.3.
SIZE_DEV, SIZE_INSIDE = 0.08, 0.3
# L-XY: measured on Cyclist + Pedestrian, boxes with enough points to trust the point centre.
XY_CLASSES, XY_MIN_POINTS, XY_LEN, XY_SHARE = ("Cyclist", "Pedestrian"), 20, 0.2, 0.6
# L-YAW: Cyclist yawed against the nearest Car, needs enough pairs before believing the ratio.
YAW_PAIRS, YAW_RATIO = 8, 0.45

_PEER_CACHE = {}


def lot_stats(boxes, ctx=None):
    """Per class: how many boxes, median l/w/h and base, share inside Table 4.3.

    With ctx, also the share of Cyclists yawed over 135° against the nearest Car.
    """
    stats = {}
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        entry = {"n": len(group), "base": statistics.median(base(b) for b in group)}
        for k in "lwh":
            entry[f"med_{k}"] = statistics.median(b[k] for b in group)
        entry["inside"] = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls]))
                              for b in group) / len(group)
        if ctx is not None:
            # How far the box base sits off the p10 of the points under its own footprint. An absolute
            # number, so it only means something next to the same class in the other lots.
            floors = [base(b) - f for b in group if (f := ctx.footprint_floor(b)) is not None]
            if floors:
                entry["base_floor"] = statistics.median(floors)
        if ctx is not None and cls == "Cyclist":
            diffs = []
            for b in group:
                cars = [o for o in ctx.neighbors(b, 8.0) if o["label"] == "Car"]
                if not cars:
                    continue
                near = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
                d = abs((b["yaw"] - near["yaw"] + math.pi) % math.tau - math.pi)
                diffs.append(min(d, math.tau - d))
            if len(diffs) >= YAW_PAIRS:
                entry["flip_ratio"] = sum(d > math.radians(135) for d in diffs) / len(diffs)
        stats[cls] = entry
    return stats


def peer_stats(ctx):
    """Median over the OTHER lots of the same data dir, so a warning can say "worse than the rest".

    Only prelabel.json is read (no point cloud), and the result is cached per data dir.
    """
    root = Path(ctx.lot_dir).parent
    fixed = ctx.fixed_dir
    key = (str(root.resolve()), str(fixed.resolve()) if fixed else "")
    if key not in _PEER_CACHE:
        cache = {}
        for lot_dir in sorted(root.glob("lo*")):
            path = lot_dir / "prelabel.json"
            if not path.is_file():
                continue
            # Compare like with like: after a fix, peers are read from their fixed file too.
            if fixed and (fixed / f"{lot_dir.name}_fixed.json").is_file():
                path = fixed / f"{lot_dir.name}_fixed.json"
            try:
                boxes = read_lot(path)
                cache[lot_dir.name] = lot_stats(boxes, LotContext(lot_dir, boxes))
            except (OSError, ValueError, KeyError):
                continue
        _PEER_CACHE[key] = cache
    mine = Path(ctx.lot_dir).name
    others = [s for name, s in _PEER_CACHE[key].items() if name != mine]
    peers = {}
    for cls in SIZES:
        rows = [s[cls] for s in others if cls in s and s[cls]["n"] >= MIN_BOXES]
        if not rows:
            continue
        peers[cls] = {k: statistics.median(r[k] for r in rows if k in r)
                      for k in ("base", "base_floor", "med_l", "med_w", "med_h", "inside", "flip_ratio")
                      if any(k in r for r in rows)}
        peers[cls]["lots"] = len(rows)
    return peers


def batch_rule_base(lot, ctx):
    """L-Z: median box base is off the README reference, the ground, and the points under the box.

    The ground is sampled around the footprint, so a box that merely stands on a kerb or a slope can
    look high without being wrong. The floor test instead takes the 10th percentile of the points inside
    the footprint with no z filter, so it does not depend on the sampled ground, and a lifted box cannot
    hide the road beneath itself the way a z filter would.
    """
    peers = peer_stats(ctx)
    evidence, flag = {}, False
    for cls, ref in REF_BASE.items():
        group = [b for b in lot if b["label"] == cls]
        if len(group) < MIN_BOXES:
            continue
        median = statistics.median(base(b) for b in group)
        grounds = [base(b) - g for b in group if (g := ctx.ground_z(b)) is not None]
        zs = [base(b) - f for b in group if (f := ctx.footprint_floor(b)) is not None]
        entry = {"n": len(group), "median_base": round(median, 3), "ref": ref, "dev_ref": round(median - ref, 3)}
        if grounds:
            entry["n_ground"] = len(grounds)
            entry["median_base_minus_ground"] = round(statistics.median(grounds), 3)
        if zs:
            entry["n_floor"] = len(zs)
            entry["median_base_minus_floor"] = round(statistics.median(zs), 3)
        if cls in peers:
            entry["peer_median_base"] = round(peers[cls]["base"], 3)
            entry["peer_lots"] = peers[cls]["lots"]
        evidence[cls.lower()] = entry
        # Starter key names, kept so a flag can still be read the way the starter template wrote it.
        evidence[f"median_base_{cls.lower()}"] = round(median, 3)
        evidence[f"n_{cls.lower()}"] = len(group)
        evidence[f"ref_{cls.lower()}"] = ref
        off_ref = abs(median - ref) > Z_REF
        off_ground = bool(grounds) and abs(statistics.median(grounds)) > Z_GROUND
        # No points under the box means the ground test is all we have. Otherwise the base must also sit
        # off the floor of its own points by more than it does in the other lots.
        off_floor = True
        if zs and cls in peers and "base_floor" in peers[cls]:
            mine_floor = statistics.median(zs)
            entry["peer_median_base_floor"] = round(peers[cls]["base_floor"], 3)
            off_floor = abs(mine_floor - peers[cls]["base_floor"]) > Z_FLOOR
            entry["floor_vs_peer"] = round(mine_floor - peers[cls]["base_floor"], 3)
        if off_ref and off_ground and off_floor:
            flag = True
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """L-SIZE: a median side differs from the other lots and few boxes fit Table 4.3."""
    peers = peer_stats(ctx)
    evidence, flag = {}, False
    for cls in ("Car", "Truck", "Pedestrian"):
        group = [b for b in lot if b["label"] == cls]
        if len(group) < MIN_BOXES or cls not in peers:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group) / len(group)
        dev = {k: (med[k] - peers[cls][f"med_{k}"]) / peers[cls][f"med_{k}"] for k in "lwh"}
        evidence[cls.lower()] = {
            "n": len(group), "median_lwh": [round(med[k], 2) for k in "lwh"],
            "peer_median_lwh": [round(peers[cls][f"med_{k}"], 2) for k in "lwh"],
            "dev": {k: round(v, 3) for k, v in dev.items()},
            "inside": round(inside, 2), "peer_inside": round(peers[cls]["inside"], 2),
            "peer_lots": peers[cls]["lots"]}
        # audit_plan.md 5 (03:10): Car inside Table 4.3 below 0.3, while the other lots sit at 0.51–0.69.
        # Needs at least 3 lots to compare with: a rare class (Pedestrian) with 2 peers is not evidence.
        enough = peers[cls]["lots"] >= 3
        if max(abs(v) for v in dev.values()) > SIZE_DEV and enough and (
                inside < SIZE_INSIDE or inside < peers[cls]["inside"] - 0.2):
            flag = True
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def xy_vector(boxes, ctx, cls):
    """Median (box centre - centre of its points) for one class, plus how many boxes point the same way."""
    vecs = []
    for b in boxes:
        if b["label"] != cls:
            continue
        pts = ctx.points_in(b)
        if len(pts) < XY_MIN_POINTS:
            continue
        vecs.append((b["x"] - float(np.median(pts[:, 0])), b["y"] - float(np.median(pts[:, 1]))))
    if len(vecs) < MIN_BOXES:
        return None
    mx, my = statistics.median(v[0] for v in vecs), statistics.median(v[1] for v in vecs)
    same = sum(1 for x, y in vecs if math.hypot(x, y) > 0.1 and x * mx + y * my > 0) / len(vecs)
    return {"n": len(vecs), "median_vector": [round(mx, 3), round(my, 3)],
            "length": round(math.hypot(mx, my), 3), "same_direction": round(same, 2)}


def peer_xy(ctx, cls):
    """Same measurement on the other lots, so a bias shared by the whole model is not blamed on one lot."""
    root = Path(ctx.lot_dir).parent
    key = ("xy", str(root.resolve()), str(ctx.fixed_dir.resolve()) if ctx.fixed_dir else "", cls)
    if key not in _PEER_CACHE:
        lengths, vecs = [], []
        for lot_dir in sorted(root.glob("lo*")):
            if lot_dir.name == Path(ctx.lot_dir).name or not (lot_dir / "prelabel.json").is_file():
                continue
            path = lot_dir / "prelabel.json"
            if ctx.fixed_dir and (ctx.fixed_dir / f"{lot_dir.name}_fixed.json").is_file():
                path = ctx.fixed_dir / f"{lot_dir.name}_fixed.json"
            try:
                boxes = read_lot(path)
                got = xy_vector(boxes, LotContext(lot_dir, boxes), cls)
            except (OSError, ValueError, KeyError):
                continue
            if got:
                lengths.append(got["length"])
                vecs.append(got["median_vector"])
        _PEER_CACHE[key] = (round(statistics.median(lengths), 3) if lengths else None,
                            [round(statistics.median(v[i] for v in vecs), 3) for i in (0, 1)] if vecs else None,
                            len(lengths))
    return _PEER_CACHE[key]


def batch_rule_xy(lot, ctx):
    """L-XY: box centre sits to one side of the LiDAR points inside it, and more than in the other lots."""
    evidence, flag = {}, False
    for cls in XY_CLASSES:
        got = xy_vector(lot, ctx, cls)
        if not got:
            continue
        peer_len, peer_vec, peer_lots = peer_xy(ctx, cls)
        got.update(peer_length=peer_len, peer_median_vector=peer_vec, peer_lots=peer_lots)
        evidence[cls.lower()] = got
        # Over 0.2 m from the points, same side for most boxes, and clearly more than the other lots.
        # The last condition is a ratio: the model's own point-centre bias is not a lot fault.
        if (got["length"] > XY_LEN and got["same_direction"] >= XY_SHARE
                and (peer_len is None or got["length"] > 1.25 * peer_len)):
            flag = True
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """L-YAW: Cyclist yawed more than 135° against the nearest Car, and more than in the other lots.

    A hint only: two-way traffic also gives a high ratio, so confirm at least 2 boxes on camera.
    """
    peers = peer_stats(ctx)
    evidence, flag = {}, False
    pairs, flipped = [], 0
    for b in lot:
        if b["label"] != "Cyclist":
            continue
        cars = [o for o in ctx.neighbors(b, 8.0) if o["label"] == "Car"]
        if not cars:
            continue
        near = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
        diff = abs((b["yaw"] - near["yaw"] + math.pi) % math.tau - math.pi)
        diff = min(diff, math.tau - diff)
        pairs.append(diff)
        flipped += diff > math.radians(135)
    if len(pairs) < YAW_PAIRS:
        return {"flag": False, "type": "L-NONE", "evidence": {"cyclist_car_pairs": len(pairs)}}
    ratio = flipped / len(pairs)
    peer = peers.get("Cyclist", {}).get("flip_ratio")
    evidence["cyclist_car_pairs"] = len(pairs)
    evidence["median_yaw_diff_deg"] = round(math.degrees(statistics.median(pairs)), 1)
    evidence["share_over_135_deg"] = round(ratio, 2)
    evidence["peer_share_over_135_deg"] = peer
    flag = ratio > YAW_RATIO and (peer is None or ratio > peer + 0.2)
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


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots, fixed_dir=None):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes, fixed_dir)
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries = []
        evidence = {}
        flagged = []
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            evidence[rule_name] = result.get("evidence", {})
            if result.get("flag"):
                flagged.append((rule_name, result))
        for rule_name, result in flagged:
            # evidence keeps the flagging rule's own numbers, the shape a reader expects. rules carries
            # every rule, so the numbers behind the rules that stayed silent are not lost on a flagged lot.
            entries.append({"lot": name, "flag": True, "type": result["type"],
                            "evidence": result.get("evidence", {}), "rule": rule_name, "rules": evidence})
        # Keep the numbers behind a clean lot too: a verdict of L-NONE is also a claim that needs evidence.
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE",
                                   "evidence": evidence, "rules": evidence}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed), args.fixed)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
