
# Báo cáo nhóm · Day 25

- **Mã nhóm và level:** MANTIS-SHRIMP · L3 · 5 người · máy chung: máy P1
- **Phân công:** [TEAM.md](../../TEAM.md) (chia vai ngẫu nhiên), lịch và chuyền lô theo vòng ở [plan.md](../../plan.md)
- **Dẫn chứng:** [thư mục bài nộp](../../ket-qua/): `audit_plan.md`, `prelabel_report.md`, `batch_report.json`, `batch_report_sau_sua.json`, `audit_log.csv`, `fix_log.csv`, `qc.csv`, `decision.md`, `diagnosis.json`, `model_defect_report.md`, `tickets/`

## T1 · Pre-label có tiết kiệm công không

Frame Day 24 `s03f58`, đối chiếu Day 24 v1 (`r2_L2_K2.csv`): pre-label → v1 tốn 3,8 công thay vì 8 khi vẽ mới (tiết kiệm 52,5 %); lượt sửa nhanh 10 box của nhóm còn lệch v1 4,8 công. Model đáng tin ở Car gần < 16 m, không đáng tin ở Cyclist và vật lớn hiếm (Bus). Chi tiết: [prelabel_report.md](../../ket-qua/prelabel_report.md).

## Bảng 6 lô

Số đo vòng 1 lấy từ `batch_checks.py` (luật đã chỉnh, xem mục 5 `audit_plan.md`). "Đáy − mặt đất" là trung vị (z − h/2 − `ground_z`) của Car.

| Lô | Chẩn đoán ban đầu (vòng 1) | Số liệu chính | Phép sửa giữ lại | Kết quả QC | Quyết định |
|---|---|---|---|---|---|
| lo1 | `L-XY` (Cyclist) | Cyclist: tâm box − tâm điểm (+0,22; −0,28) m, dài 0,38 m, 76 % cùng hướng (n = 58; lô khác 0,01–0,05); 3/3 box mở cùng hướng | Cyclist `dx −0,22, dy +0,28` (69 box): lệch 0,384 → 0,121 m, hết cờ lô | 7/11 lỗi chính, đều E6 (0,64) | **Release** |
| lo2 | `L-NONE` | đáy − mặt đất +0,08; Car dài 4,39 (+9 %) nhưng Cyclist cao 1,48 (−15 %), lệch không cùng chiều; 3 box mở chỉ lỗi lẻ (E3, E7) | không sửa | 10/11: E6 7, E4 2, E2 1 (E6 0,64) | **Release** |
| lo3 | `L-NONE` | đáy − mặt đất +0,05; Car trong Bảng 4.3 0,61; Cyclist ngược 0,41 (dưới ngưỡng, chưa kiểm camera); vòng 3 mở 2 box: lỗi lẻ E6, E7 | không sửa | 3/9: E6 2, E2 1 (E6 0,22) | **Release** |
| lo4 | `L-SIZE` (Car) | Car 3,54 × 1,49 × 1,27, **0 %** trong Bảng 4.3 (lô khác 0,51–0,69); 2/3 Car mở: box nhỏ hơn khối điểm 12–15 % | Car `scale 1,176` (l, w, h) + `keep-base` (135 box): 4,16 × 1,75 × 1,50, 64 % trong bảng, E3 49 → 2 cờ, hết cờ lô | 9/12: E6 7, E2 1, E7 1; không còn E3 (E6 0,58) | **Release** |
| lo5 | `L-NONE` | đáy − mặt đất +0,14; Pedestrian +0,49 nhưng chỉ 10 box | không sửa (vòng 2–3 mở 5 box: đều box ma lẻ) | 2/8: E6 2 (E6 0,25) | **Release** |
| lo6 | `L-Z` | đáy − mặt đất Car +0,52, Cyclist +0,56 (lô khác +0,03…+0,21); 3/3 box mở xác nhận; vòng 3: 2 Car khác đứng đúng mặt đất (+0,18, +0,15) | `dz −0,45` mọi class (192 box): Car +0,068, Cyclist +0,105, E2 135 → 73 cờ | 8/9: E6 6, E4 2; không còn E2 (E6 0,67) | **Release** |

## Nguyên nhân gốc (P1)

Theo luật ở mục 4 `audit_plan.md`: lệch đều theo z / kích thước trên **một** lô → `quy trình` (khâu xuất, đổi đơn vị); lệch xy cùng hướng → `cảm biến` (calib); cùng lỗi ở mọi lô → `model`.

| Lô | Lỗi | Nguyên nhân gốc | Vì sao |
|---|---|---|---|
| lo6 | `L-Z` | `quy trình` | Mọi class cùng nâng ~0,45–0,55 m chỉ ở lo6; 5 lô khác cùng model đặt đáy đúng → không phải model, là gốc z sai ở khâu xuất lô này |
| lo4 | `L-SIZE` | `quy trình` | Chỉ Car co đúng một hệ số ~0,85 (dài −12 %, rộng −14 %, cao −15 %); Cyclist, Pedestrian lo4 và Car 5 lô khác bình thường → phép co giãn áp nhầm khi xuất |
| lo1 | `L-XY` | `cảm biến` | Box lệch cùng một vectơ ~(+0,22; −0,28) m so với khối điểm ở 76 % Cyclist (3/3 box mở xác nhận); 5 lô khác 0,01–0,05 m → lệch calib/đổi trục LiDAR của lô này |
| lo2, lo3, lo5 | `L-NONE` | – | Cả 6 lô Release nên không cần `root_cause` bắt buộc; lỗi chung của model (box ma E6, box trên xe ghi, Cyclist ngược) ghi ở `model_defect_report.md`, TK-05/06/07 |

Lỗi chung của model (ghi vào `model_defect_report.md`, không phải lỗi lô): Cyclist quay ngược so với Car gần nhất 0,13–0,41 ở mọi lô; E2 đáy lệch > 0,3 m ở cả 6 lô (vỉa hè, nền dốc); Pedestrian dài > 0,9 m ở nhiều lô.

## Ngân sách

Theo `python scripts/audit_report.py ket-qua/audit_log.csv` lúc khóa (19:30 ngày 12/12): **35/40 lượt** (lo1 7, lo2 5, lo3 8, lo4 5, lo5 5, lo6 5), còn dư 5. Báo cáo sau sửa: **cả 6 lô `L-NONE`**.

## Luật quyết định (P1)

Giữ bảng Release / Hold / Rework của README, thêm một luật cho box ma (E6) vì lỗi này có ở mọi lô: lô có tỉ lệ E6 `chinh` trong QC ≥ 2 lần trung vị 5 lô còn lại → Rework (`model`); còn lại Release và ghi E6 vào báo cáo lỗi model. Chi tiết và lý do: mục 5 `audit_plan.md` (thay đổi 17:05).

## Cảnh báo nhầm của script

Luật mẫu `batch_rule_base` so đáy box với tham chiếu README cố định nên cờ `L-Z` cả lo1, lo3, lo4; so với mặt đất quanh box các lô này chỉ lệch +0,05…+0,21 m (Cyclist/Pedestrian đứng trên vỉa hè). Nhóm thêm điều kiện so với `ground_z`.

## Kết luận sau phản biện và điều nhóm bỏ sót

**Quyết định giữ nguyên: cả 6 lô Release**, không tạo `verdict_revised.json`. Đến lúc nộp nhóm không nhận được đáp án lỗi thật của từng lô hay vòng phản biện với nhóm khác, nên không có căn cứ mới để đổi. Lý do giữ, theo số liệu:

- **3 lô đã sửa không còn lỗi cả lô.** `batch_report_sau_sua.json` cả 6 lô `L-NONE`. lo6: Car đáy − mặt đất +0,518 → +0,068 m, QC lo6 không còn E2. lo4: Car trong Bảng 4.3 0 % → 64 %, QC lo4 không còn E3. lo1: Cyclist lệch tâm 0,384 → 0,121 m.
- **Lỗi lặp trong QC là lỗi chung của model, không phải lỗi lô.** E6 `chinh` chiếm 0,22–0,67 mẫu QC ở cả 6 lô; lô cao nhất (lo6 0,67) chỉ gấp 1,14 lần trung vị các lô kia, dưới ngưỡng 2 lần của luật nhóm. Ghi ở `model_defect_report.md`, TK-05, TK-06, TK-07.
- Mã khác E6 không vượt 30 % mẫu ở lô nào (cao nhất E4 lo6 2/9 = 22 %).

**Điều nhóm bỏ sót (slide 4):**

1. **Tin LiDAR khi chưa xem ảnh.** Vòng 1–2 nhóm đo box bằng số điểm và đáy box; đến QC mới thấy box ma chiếm phần lớn lỗi (33/60 box E6, 31 ở mức `chinh`), nhiều box vẫn có hàng trăm điểm vì đặt lên cột, tường, bụi cây. Script `batch_checks.py` không có luật cho box ma nên không cảnh báo.
2. **Bằng chứng sau sửa còn mỏng.** Vòng 3 rút ngẫu nhiên nên nhiều box mở ra là box ma, không đo được phép sửa: lo1 mới xác nhận 2 Cyclist thật, lo4 phải chuyển sang đo cả lô (tỉ số box/khối điểm 1,03 → 1,20). Nên rút vòng 3 trong các box có ≥ 80 điểm và khối điểm đúng dáng vật.
3. **Luật box ma đặt muộn (17:05)**, sau khi đã có QC lo1, lo2, lo5, lo6. Luật nên có trong `audit_plan.md` từ đầu, cùng cách chấm mức E6 `chinh` / `nhe`.
4. **Ngân sách còn dư 5/40** mà không dùng để mở thêm box xác nhận lo1, lô có bằng chứng sau sửa ít nhất.
