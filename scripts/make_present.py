"""Tạo ket-qua/present.pdf (5 slide) từ số liệu trong ket-qua/.

Chạy:  python scripts/make_present.py [--out ket-qua/present.pdf]

Số liệu đọc trực tiếp từ diagnosis.json, batch_report*.json, audit_log.csv, fix_log.csv,
audit_plan.md (bảng ngân sách) và verdict_revised.json nếu có, nên chạy lại sau mỗi lần cập nhật.
Phần chữ chỉ con người biết (điều bỏ sót, bài học) điền ở MANUAL bên dưới.
Slide chỉ có bảng, biểu đồ, chữ: không chèn ảnh camera, CVAT hay BEV (RULES.md).
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import textwrap
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
KQ = ROOT / "ket-qua"
LOTS = [f"lo{i}" for i in range(1, 7)]
GROUP = "MANTIS-SHRIMP"

# ---- Phần chữ điền tay (sau T7–T8). Mỗi dòng nên có số. ----
MANUAL = {
    "missed": [
        "(bổ sung sau khi Coach công bố đáp án ở T7)",
        "Chưa kiểm: đáy Car lo5 +0,14 m chưa xác nhận trên xe thật: cả 5 box mở ở lo5 (vòng 2, 3) đều là box ma lẻ, chỉ dựa số đo cả lô",
        "Chưa kiểm: lo4 sau scale 1,176 không có box mở nào xác nhận trực tiếp (2 box vòng 3 là lỗi lẻ); chỉ dựa đo cả lô box/khối điểm 1,03 → 1,20 (5 lô kia 1,15–1,29)",
        "L-YAW lo3: mở 3 Cyclist, 0/3 xác nhận, 1 box bị che không xác định hướng",
    ],
    "false_alarms": [
        "rule_base (E2) cờ 400 box ở cả 6 lô: vỉa hè, nền dốc lệch +0,15 m ở lo4, lo5 (lo6 +0,60 m)",
        "Luật mẫu L-Z so với tham chiếu README cờ nhầm lo1, lo3, lo4; thêm điều kiện |đáy − ground_z| > 0,3 m",
        "L-SIZE lo5 dựa trên 10 Pedestrian, 2 lô so sánh; siết cần ≥ 3 lô so sánh",
        "rule_points (E6) cờ 50 box: vật xa, bị che cũng ít điểm, không phải box ma",
    ],
    "misses": [
        "E5 thiếu box, E6 box ma, E4 sai class: script chỉ đọc hình học",
        "L-YAW lo3 tỉ lệ ngược 0,41 (lô khác 0,13–0,37) dưới ngưỡng 0,45: còn mở, cần camera",
        "Box trên chính xe ghi: 31 box tâm < 2,5 m ở cả 6 lô (TK-07), không luật nào bắt; Day 24 pre-label cũng có 19",
    ],
    "lesson": [
        "Model đúng ở số đông nhưng sai đều cả lô thì nhìn từng box sẽ không thấy: lo4 Car 0 % trong Bảng 4.3 so với 51–69 % ở 5 lô kia; lo6 đáy +0,52 m so với +0,03…+0,21 m.",
        "Luôn so một lô với các lô khác của cùng model trước khi tin, rồi mở ≥ 2/3 box để xác nhận.",
        "Ngược lại, cờ từng box (400 cờ E2) không phải bằng chứng lỗi cả lô: phải có số so lô khác.",
        "Sửa xong cả lô vẫn còn lỗi lẻ nhiều (box ma E6 ở mọi lô, kể cả box trên xe ghi): quyết định lô dựa trên so lô khác, lỗi lẻ ghi phiếu.",
    ],
}


def vn(x: float, d: int = 2, sign: bool = False) -> str:
    s = f"{x:+.{d}f}" if sign else f"{x:.{d}f}"
    return s.replace(".", ",")


def load_json(name: str):
    p = KQ / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def load_csv(name: str) -> list[dict]:
    p = KQ / name
    if not p.exists():
        return []
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def by_lot(report) -> dict:
    return {r["lot"]: r for r in (report or [])}


def summarize(entry: dict | None) -> str:
    """Một dòng số liệu chính cho một lô từ batch_report."""
    if not entry:
        return "chưa có"
    ev, rule = entry.get("evidence", {}), entry.get("rule", "")
    # batch_rule_base also writes flat starter keys (median_base_car …) beside the per-class dicts.
    classes = {cls: e for cls, e in ev.items() if isinstance(e, dict)}
    parts = []
    if rule == "batch_rule_xy":
        for cls, e in classes.items():
            parts.append(f"{cls}: tâm box − tâm điểm {vn(e['length'])} m, "
                         f"{e['same_direction']:.0%} cùng hướng (n={e['n']}); lô khác {vn(e['peer_length'])} m")
    elif rule == "batch_rule_size":
        for cls, e in classes.items():
            l, w, h = e["median_lwh"]
            pl, pw, ph = e["peer_median_lwh"]
            parts.append(f"{cls} {vn(l)}×{vn(w)}×{vn(h)} m, {e['inside']:.0%} trong Bảng 4.3 (n={e['n']}); "
                         f"lô khác {vn(pl)}×{vn(pw)}×{vn(ph)}, {e['peer_inside']:.0%}")
    elif rule == "batch_rule_base":
        for cls, e in classes.items():
            parts.append(f"{cls} đáy − mặt đất {vn(e['median_base_minus_ground'], sign=True)} m (n={e['n_ground']})")
    else:  # L-NONE: báo vài chỉ số của Car
        base = ev.get("batch_rule_base", {}).get("car")
        size = ev.get("batch_rule_size", {}).get("car")
        if base:
            parts.append(f"car đáy − mặt đất {vn(base['median_base_minus_ground'], sign=True)} m")
        if size:
            parts.append(f"{size['inside']:.0%} trong Bảng 4.3")
        parts = ["; ".join(parts)] if parts else ["không chỉ số vượt ngưỡng"]
    return "; ".join(parts)


def plan_budget() -> dict[str, int]:
    p = KQ / "audit_plan.md"
    out = {}
    if p.exists():
        for m in re.finditer(r"^\|\s*(lo[1-6])\s*\|(?:[^|]*\|){4}\s*(\d+)\s*\|", p.read_text(encoding="utf-8"), re.M):
            out[m.group(1)] = int(m.group(2))
    return out


def final_verdicts(diag: dict) -> dict[str, dict]:
    lots = {k: dict(v) for k, v in (diag or {}).get("lots", {}).items()}
    rev = load_json("verdict_revised.json")
    if rev:
        for lot, v in rev.get("lots", {}).items():
            lots.setdefault(lot, {}).update(v)
            lots[lot]["revised"] = True
    return lots


# ---------------- vẽ ----------------
W, H = 13.33, 7.5  # 16:9


def new_slide(pdf: PdfPages, n: int, title: str):
    fig = plt.figure(figsize=(W, H))
    fig.text(0.04, 0.93, f"{n}. {title}", fontsize=24, weight="bold")
    fig.text(0.96, 0.03, f"{GROUP} · Day 25", fontsize=10, ha="right", color="#666")
    return fig


def wrap(s: str, width: int) -> str:
    return "\n".join(textwrap.wrap(str(s), width)) or ""


def table(fig, rect, header, rows, widths, fontsize=10, wraps=None):
    ax = fig.add_axes(rect)
    ax.axis("off")
    wraps = wraps or [30] * len(header)
    cells = [[wrap(c, wraps[i]) for i, c in enumerate(r)] for r in rows]
    t = ax.table(cellText=cells, colLabels=header, colWidths=widths, loc="upper left", cellLoc="left")
    t.auto_set_font_size(False)
    t.set_fontsize(fontsize)
    lines = [max(c.count("\n") + 1 for c in r) for r in cells]
    unit = 1.0 / (sum(lines) + 1.5)
    for (r, c), cell in t.get_celld().items():
        cell.set_edgecolor("#bbb")
        cell.PAD = 0.03
        if r == 0:
            cell.set_height(unit * 1.5)
            cell.set_facecolor("#e8eef7")
            cell.set_text_props(weight="bold")
        else:
            cell.set_height(unit * lines[r - 1])
    return ax


def bullets(fig, x, y, items, fontsize=13, width=95, step=0.055):
    for it in items:
        txt = wrap(it, width)
        fig.text(x, y, "• " + txt.replace("\n", "\n   "), fontsize=fontsize, va="top")
        y -= step * (txt.count("\n") + 1)
    return y


def slide1(pdf, diag, before, after, fixes):
    fig = new_slide(pdf, 1, "Lô hỏng và số liệu")
    fixmap = {f["lot"]: f for f in fixes}
    rows = []
    for lot in LOTS:
        d = diag["lots"].get(lot, {})
        fx = fixmap.get(lot)
        fix_txt = f"{fx['class']}: {fx['param']} {fx['value'].replace('.', ',')} ({fx['n_boxes']} box)" if fx else "không sửa"
        res = fx["after"] if fx else "— (giữ nguyên)"
        rows.append([lot, f"{d.get('type', '')} {d.get('scope', '')}".strip(), summarize(before.get(lot)), fix_txt, res])
    table(fig, [0.04, 0.08, 0.92, 0.8], ["Lô", "Chẩn đoán", "Số liệu script (trước sửa)", "Phép sửa", "Sau sửa"],
          rows, [0.05, 0.12, 0.38, 0.2, 0.25], fontsize=9.5, wraps=[5, 14, 55, 26, 34])
    pdf.savefig(fig)
    plt.close(fig)


def slide2(pdf, audit):
    fig = new_slide(pdf, 2, "Ngân sách đã dùng")
    opened = [r for r in audit if r.get("opened", "").upper() == "Y"]
    per_lot = Counter(r["lot"] for r in opened)
    plan = plan_budget()
    ax = fig.add_axes([0.07, 0.15, 0.5, 0.65])
    x = range(len(LOTS))
    ax.bar([i - 0.2 for i in x], [plan.get(l, 0) for l in LOTS], 0.4, label="kế hoạch", color="#c9d6ea")
    ax.bar([i + 0.2 for i in x], [per_lot.get(l, 0) for l in LOTS], 0.4, label="đã mở", color="#3a6ea5")
    for i, l in enumerate(LOTS):
        ax.text(i + 0.2, per_lot.get(l, 0) + 0.1, str(per_lot.get(l, 0)), ha="center", fontsize=11)
    ax.set_xticks(list(x), LOTS)
    ax.set_ylabel("lượt mở box")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    total = len(opened)
    fig.text(0.62, 0.78, f"{total} / 40 lượt", fontsize=40, weight="bold", color="#3a6ea5")
    who = Counter(r["reviewer"] for r in opened)
    lines = [f"Theo người mở: " + ", ".join(f"{k} {v}" for k, v in sorted(who.items())),
             f"Còn lại: {40 - total} lượt",
             "Nguồn: ket-qua/audit_log.csv (opened=Y), kế hoạch ở mục 3 audit_plan.md"]
    bullets(fig, 0.62, 0.62, lines, fontsize=13, width=48)
    pdf.savefig(fig)
    plt.close(fig)


def slide3(pdf, diag, before):
    fig = new_slide(pdf, 3, "Script cảnh báo đúng và nhầm chỗ nào")
    rows = []
    for lot in LOTS:
        s = before.get(lot, {})
        d = diag["lots"].get(lot, {})
        same = "khớp" if s.get("type") == d.get("type") else "khác"
        rows.append([lot, s.get("type", "?"), s.get("rule", "") or "—", d.get("type", "?"), same])
    table(fig, [0.04, 0.42, 0.45, 0.45], ["Lô", "Script", "Luật", "Nhóm kết luận", ""],
          rows, [0.1, 0.22, 0.32, 0.24, 0.12], fontsize=11, wraps=[6, 12, 18, 12, 6])
    fig.text(0.53, 0.86, "Cảnh báo nhầm", fontsize=15, weight="bold")
    y = bullets(fig, 0.53, 0.81, MANUAL["false_alarms"], fontsize=11, width=62, step=0.04)
    fig.text(0.53, y - 0.02, "Script bỏ sót", fontsize=15, weight="bold")
    bullets(fig, 0.53, y - 0.07, MANUAL["misses"], fontsize=11, width=62, step=0.04)
    pdf.savefig(fig)
    plt.close(fig)


def qc_summary(qc: list[dict]) -> dict[str, str]:
    """'lỗi/đã chấm' và mã nhiều nhất cho mỗi lô, chỉ tính dòng đã có reviewer và code."""
    out = {}
    for lot in LOTS:
        done = [r for r in qc if r["lot"] == lot and r.get("reviewer", "").strip() and r.get("code", "").strip()]
        if not done:
            out[lot] = "chưa chấm"
            continue
        errs = Counter(r["code"].strip().upper() for r in done if r["code"].strip().upper() != "OK")
        top = ", ".join(f"{c} {n}" for c, n in errs.most_common(2))
        out[lot] = f"{sum(errs.values())}/{len(done)} lỗi" + (f" ({top})" if top else "")
    return out


def slide4(pdf, diag, qc):
    fig = new_slide(pdf, 4, "Quyết định, nguyên nhân gốc, điều bỏ sót")
    lots = final_verdicts(diag)
    qcs = qc_summary(qc)
    rows = []
    for lot in LOTS:
        v = lots.get(lot, {})
        verdict = v.get("verdict") or "chưa chốt"
        if v.get("revised"):
            verdict += " (đổi)"
        qc_txt = qcs[lot] + (f"; thiếu: {v['qc_shortfall']}" if v.get("qc_shortfall") else "")
        rows.append([lot, verdict, v.get("root_cause", "") or "—", qc_txt, v.get("evidence", "")])
    table(fig, [0.04, 0.33, 0.92, 0.55], ["Lô", "Quyết định", "Nguyên nhân gốc", "QC (qc.csv)", "Vì sao giữ / đổi (số liệu)"],
          rows, [0.05, 0.1, 0.1, 0.15, 0.6], fontsize=8, wraps=[5, 11, 11, 20, 104])
    fig.text(0.04, 0.27, "Điều tôi bỏ sót / chưa kiểm", fontsize=15, weight="bold")
    bullets(fig, 0.04, 0.22, MANUAL["missed"], fontsize=11, width=150, step=0.038)
    pdf.savefig(fig)
    plt.close(fig)


def slide5(pdf):
    fig = new_slide(pdf, 5, "Một bài học về việc tin kết quả của model")
    bullets(fig, 0.06, 0.8, MANUAL["lesson"], fontsize=17, width=80, step=0.075)
    pdf.savefig(fig)
    plt.close(fig)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(KQ / "present.pdf"))
    ap.add_argument("--png", metavar="DIR", help="thêm: lưu từng slide thành PNG để xem nhanh (ví dụ local/slides)")
    a = ap.parse_args()
    plt.rcParams["font.family"] = "DejaVu Sans"  # đi kèm matplotlib, có dấu tiếng Việt
    diag = load_json("diagnosis.json") or {"lots": {}}
    before = by_lot(load_json("batch_report.json"))
    after = by_lot(load_json("batch_report_sau_sua.json"))
    audit, fixes = load_csv("audit_log.csv"), load_csv("fix_log.csv")
    with PdfPages(a.out) as pdf:
        if a.png:
            Path(a.png).mkdir(parents=True, exist_ok=True)
            save, count = pdf.savefig, [0]

            def savefig(fig, **kw):
                count[0] += 1
                fig.savefig(Path(a.png) / f"slide{count[0]}.png", dpi=80)
                save(fig, **kw)

            pdf.savefig = savefig
        slide1(pdf, diag, before, after, fixes)
        slide2(pdf, audit)
        slide3(pdf, diag, before)
        slide4(pdf, diag, load_csv("qc.csv"))
        slide5(pdf)
    print(f"đã ghi {a.out} (5 slide)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
