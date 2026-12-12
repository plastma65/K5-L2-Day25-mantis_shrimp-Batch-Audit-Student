# Quyết định cho 6 lô · Nhóm MANTIS-SHRIMP

Seed QC: `random.seed("MANTIS-SHRIMP")` (`random.Random("MANTIS-SHRIMP")` trong `qc_sample.py`) · lệnh: `python scripts/qc_sample.py draw data --group MANTIS-SHRIMP --fixed ket-qua --out ket-qua/qc.csv` · số box: **60** (lo1 11, lo2 11, lo3 9, lo4 12, lo5 8, lo6 9; lô nào cũng ≥ 8, trong 50 m, rút trên tệp cuối)

Người chấm theo lô (mã vai): lo1, lo2 P1 · lo3 P2 · lo4 P3 · lo5 P4 · lo6 P5. Số liệu tổng hợp bằng `python scripts/qc_sample.py summary ket-qua/qc.csv --data data --fixed ket-qua`. Quyết định áp cho **tệp cuối** (`final_file`), không áp cho pre-label gốc.

| Lô | Quyết định | Lỗi cả lô | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
|---|---|---|---|---:|---|---|
| lo1 | **Release** | `L-XY` Cyclist, đã sửa dx −0,22, dy +0,28 (`lo1_fixed.json`) | 7/11 (E6 7) | 0 | cảm biến (lỗi đã sửa) | Trước sửa: Cyclist tâm box − tâm điểm 0,27 m, 82 % cùng hướng (n = 61); `batch_report_sau_sua.json` hết cờ. QC: E6 `chinh` 0,64, bằng 1,09 lần trung vị 5 lô kia (0,58), dưới ngưỡng 2 lần; không mã khác lặp |
| lo2 | **Release** | `L-NONE` | 10/11 (E6 7, E4 2, E2 1) | 0 | — | Không chỉ số cả lô vượt ngưỡng; P2 mở 3 box. QC: E6 `chinh` 0,64 (1,09 lần trung vị 0,58); E4 2/11 = 18 %, E2 1/11, dưới 30 % |
| lo3 | **Release** | `L-NONE` | 3/9 (E6 2, E2 1) | 0 | — | Car đáy − mặt đất +0,05 m, lệch tâm 0,07 m; nghi `L-YAW` (Cyclist ngược 0,41) không xác nhận: 0/3 box mở thấy quay ngược. QC: E6 `chinh` 0,22 (0,35 lần trung vị 0,64) |
| lo4 | **Release** | `L-SIZE` Car, đã sửa scale 1,176 giữ đáy (`lo4_fixed.json`) | 9/12 (E6 7, E2 1, E7 1) | 0 | quy trình (lỗi đã sửa) | Car 3,54 × 1,49 × 1,27 → 4,16 × 1,75 × 1,50 m; Bảng 4.3 0 % → 64 %; E3 49 → 2; hết cờ `L-SIZE`. QC: không box nào còn E3; E6 `chinh` 0,58 (0,92 lần trung vị 0,64); E2, E7 mỗi mã 1/12 |
| lo5 | **Release** | `L-NONE` | 2/8 (E6 2) | 0 | — | Car đáy − mặt đất +0,14 m (dưới ngưỡng 0,15), 69 % trong Bảng 4.3; P5 mở 3 box, P1 mở 2 box, đều lỗi lẻ. QC: E6 `chinh` 0,25 (0,39 lần trung vị 0,64); 2 box `nhe` (E6, E2) bị che |
| lo6 | **Release** | `L-Z` mọi class, đã sửa dz −0,45 (`lo6_fixed.json`) | 8/9 (E6 6, E4 2) | 0 | quy trình (lỗi đã sửa) | Đáy − mặt đất Car +0,52 → +0,07 m, Cyclist +0,56 → +0,11 m; hết cờ `L-Z`; QC không còn E2. E6 `chinh` 0,67 (1,14 lần trung vị 0,58); E4 2/9 = 22 %, dưới 30 % |

## Phép tính luật box ma (E6)

Tỉ lệ E6 mức `chinh` trong mẫu QC: lo1 7/11 = 0,636 · lo2 7/11 = 0,636 · lo3 2/9 = 0,222 · lo4 7/12 = 0,583 · lo5 2/8 = 0,250 · lo6 6/9 = 0,667.

| Lô | Tỉ lệ E6 `chinh` | Trung vị 5 lô còn lại | Gấp | ≥ 2 lần? |
|---|---:|---:|---:|---|
| lo1 | 0,636 | 0,583 | 1,09 | không |
| lo2 | 0,636 | 0,583 | 1,09 | không |
| lo3 | 0,222 | 0,636 | 0,35 | không |
| lo4 | 0,583 | 0,636 | 0,92 | không |
| lo5 | 0,250 | 0,636 | 0,39 | không |
| lo6 | 0,667 | 0,583 | 1,14 | không |

Không lô nào có tỉ lệ E6 gấp 2 lần các lô kia. E6 là lỗi chung của model trên cả 6 lô (box đặt lên bụi cây, hàng rào, cột, tường; box trên chính xe ghi), đã ghi trong `model_defect_report.md` và phiếu TK-05, TK-06, TK-07. Theo README, lỗi chung của model không làm một lô thành Rework.

`qc_sample.py summary` gợi ý Rework cho lo1, lo2, lo4, lo6 vì E6 lặp trên 30 % mẫu. Nhóm không theo gợi ý này vì luật E6 ở trên (thay đổi 17:05, mục 5 `audit_plan.md`).

Luật quyết định nhóm dùng: giữ bảng Release / Hold / Rework của README và mục 4 `audit_plan.md`, thêm luật box ma của thay đổi 17:05. Lô dưới 8 box QC → Hold, ghi `qc_shortfall` (không lô nào thiếu). Mã khác E6 lặp trên 30 % mẫu → Rework (cao nhất là E4 ở lo6, 22 %). Lô còn cờ lỗi cả lô trong `batch_report_sau_sua.json` → Rework (không lô nào còn cờ). Còn lại → Release, lỗi lẻ ghi vào phiếu lỗi. Kết quả: **cả 6 lô Release**.
