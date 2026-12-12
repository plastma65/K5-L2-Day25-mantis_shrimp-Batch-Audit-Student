"""Open one box without CVAT: LiDAR numbers + the box drawn on the best camera image.

    python scripts/box_view.py data lo5 s02f33 p18 --out local/view_lo5_s02f33_p18.png
    python scripts/box_view.py data lo6 s05f41 p7 --dz -0.45 --out local/view.png   # red = file, green = after the shift

box_id is p<n>, the position in its frame of prelabel.json (or --file lo<n>_fixed.json), as qc.csv and flags.csv use.
Every box you look at with this tool is an opening: write one audit_log.csv row with opened=Y.
Keep the PNG in local/ (camera images must not go to the public fork).
"""

import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import batch_checks as B  # noqa: E402

EDGES = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]


def corners(box, dx=0.0, dy=0.0, dz=0.0, scale=(1.0, 1.0, 1.0)):
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    l, w, h = box["l"] * scale[0], box["w"] * scale[1], box["h"] * scale[2]
    out = []
    for su in (-1, 1):
        for sv in (-1, 1):
            for sh in (-1, 1):
                u, v = su * l / 2, sv * w / 2
                out.append((box["x"] + dx + c * u - s * v, box["y"] + dy + s * u + c * v, box["z"] + dz + sh * h / 2))
    return np.array(out)


def to_lidar(points):
    """VF frame (x left, y back, z up) -> calib LiDAR frame (x forward, y left, z up)."""
    return np.stack([-points[:, 1], points[:, 0], points[:, 2]], 1)


def project(points, cam):
    T = np.linalg.inv(np.array(cam["cam_to_velo"]))
    K = np.array(cam["cam_intrinsic"])
    p = np.c_[to_lidar(points), np.ones(len(points))] @ T.T
    uv = p[:, :3] @ K.T
    return uv[:, :2] / uv[:, 2:3], p[:, 2]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("lot")
    ap.add_argument("frame")
    ap.add_argument("box_id")
    ap.add_argument("--file", type=Path, help="lot file to read instead of data/<lot>/prelabel.json")
    ap.add_argument("--dx", type=float, default=0.0)
    ap.add_argument("--dy", type=float, default=0.0)
    ap.add_argument("--dz", type=float, default=0.0)
    ap.add_argument("--scale", type=float, nargs=3, default=(1.0, 1.0, 1.0), metavar=("L", "W", "H"))
    ap.add_argument("--cam", help="camera name, default: the one that sees the box most centrally")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    lot_dir = args.data / args.lot
    doc = json.loads((args.file or lot_dir / "prelabel.json").read_text(encoding="utf-8"))
    n = int(args.box_id[1:])
    raw = doc["frames"][args.frame][n - 1]
    box = {k: float(raw[s]) for k, s in (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
    box.update(yaw=float(raw["yaw"]) % math.tau, frame=args.frame, label=raw["label"])
    ctx = B.LotContext(lot_dir, [box])
    pin = ctx.points_in(box)
    ground = ctx.ground_z(box)
    print(f"{args.lot} {args.frame} {args.box_id} {raw['label']} pp_id={raw.get('pp_id')} score={raw.get('score')} warn={raw.get('warn')!r}")
    print(f"  distance {math.hypot(box['x'], box['y']):.1f} m, size {box['l']:.2f} x {box['w']:.2f} x {box['h']:.2f}, yaw {box['yaw']:.2f}")
    print(f"  base {B.base(box):+.2f}, ground {'?' if ground is None else f'{ground:+.2f}'}, "
          f"base - ground {'?' if ground is None else f'{B.base(box) - ground:+.2f}'} m")
    print(f"  points in box {len(pin)}")
    if len(pin) >= 5:
        ext = pin[:, :3].max(0) - pin[:, :3].min(0)
        print(f"  point extent x {ext[0]:.2f}, y {ext[1]:.2f}, z {ext[2]:.2f}; "
              f"box centre - point centre ({box['x'] - pin[:, 0].mean():+.2f}, {box['y'] - pin[:, 1].mean():+.2f}) m; "
              f"top of points above ground {'?' if ground is None else f'{np.percentile(pin[:, 2], 98) - ground:.2f}'} m")

    calib = json.loads((lot_dir / "calib.json").read_text(encoding="utf-8"))[args.frame[:3]]["calib"]
    base_corners = corners(box)
    best = None
    for name, cam in calib.items():
        image = lot_dir / "cameras" / args.frame / f"{name}.jpg"
        if not image.is_file() or (args.cam and name != args.cam):
            continue
        uv, depth = project(base_corners, cam)
        if (depth <= 0.5).any():
            continue
        cx, cy = uv.mean(0)
        if not (0 <= cx <= 1920 and 0 <= cy <= 1020):
            continue
        if best is None or abs(cx - 960) < best[0]:
            best = (abs(cx - 960), name, cam, image)
    if best is None:
        print("  no camera sees this box")
        return
    _, name, cam, image = best
    img = Image.open(image).convert("RGB")
    draw = ImageDraw.Draw(img)
    around = ctx.points_in(dict(box, h=box["h"] + 3, z=box["z"] - 0.5))[:, :3]
    uv, depth = project(around, cam)
    for (x, y), d in zip(uv, depth):
        if d > 0:
            draw.point((x, y), fill=(255, 255, 0))
    drawn = []
    shifted = any((args.dx, args.dy, args.dz)) or tuple(args.scale) != (1.0, 1.0, 1.0)
    for colour, c in (((255, 0, 0), base_corners),) + ((((0, 255, 0), corners(box, args.dx, args.dy, args.dz, args.scale)),) if shifted else ()):
        uv, _ = project(c, cam)
        drawn.append(uv)
        for i, j in EDGES:
            draw.line([tuple(uv[i]), tuple(uv[j])], fill=colour, width=3)
    u = np.vstack(drawn)
    x0, y0 = u.min(0) - 150
    x1, y1 = u.max(0) + 150
    args.out.parent.mkdir(parents=True, exist_ok=True)
    img.crop((max(0, x0), max(0, y0), min(img.width, x1), min(img.height, y1))).save(args.out)
    print(f"  camera {name} -> {args.out} (red = box in file{', green = shifted' if shifted else ''}; yellow = LiDAR around the box)")


if __name__ == "__main__":
    main()
