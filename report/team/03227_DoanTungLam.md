# Báo cáo cá nhân · Day 25 · P4 (QC) · Doãn Tùng Lâm · 03227 (MSSV 2A202603227)

Nhóm MANTIS-SHRIMP · vai P4: QC (rút mẫu ≥ 60 box, `qc.csv`, `decision.md`); giữ task lo5 (CVAT task 41, 182 box); vòng 1 lo5, vòng 2 lo4, vòng 3 lo3.

## Phiếu cá nhân (điền trước T7)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Không đo T1 (P1, P5 làm); tôi dùng kết quả `prelabel_report.md`: pre-label tiết kiệm 52,5 % công | Model đáng tin ở Car gần, yếu ở Cyclist và vật lớn hiếm | Khi QC, xem kỹ Cyclist và box xa |
| Lô của tôi ở vòng 1 (lo5) | Nghiêng `L-NONE`; chưa đủ căn cứ cho lỗi cả lô | Car (n = 123): đáy − mặt đất +0,14 m (4 lô sạch +0,05…+0,09, lo6 +0,52), dưới ngưỡng 0,15; 69 % trong Bảng 4.3 (cao nhất 6 lô); tâm box − tâm điểm 0,01 m; yaw ngược 0,31 (lô khác 0,22–0,38). Cyclist (n = 49): +0,03 m, 94 % trong bảng, lệch tâm 0,02 m. Pedestrian đáy +0,49 m nhưng chỉ 10 box, và điểm thấp nhất trong box cũng cao hơn mặt đất ~như đáy box (ví dụ `s02f33:p18` đáy +1,06, điểm thấp nhất +1,50) nên box bám đúng vật, không phải box lơ lửng | Vòng 2 (P5) mở 3 box ngẫu nhiên, trong đó 1 Car để kiểm đáy +0,14 m và 1 Pedestrian cao (`s02f33:p18` hoặc `s05f19:p7`) xem có phải E4 (vật trên xe/bục) không; 6/10 Pedestrian dài > 0,9 m là E3 lẻ, ghi phiếu |
| Lô của tôi ở vòng 2 (lo4) | `L-SIZE` trên Car: box co ~15 %; sửa `--class Car --scale-l/w/h 1.176 --keep-base` (135 box) | Trước: Car 3,54 × 1,49 × 1,27 m, 0 % trong Bảng 4.3 (5 lô kia 4,04 × 1,74 × 1,50, 51–69 %); Cyclist, Pedestrian lo4 bình thường. Mở 3 Car (task xem 42): `s04f07:p6` box/vật dài 0,87, rộng 0,94; `s05f09:p5` 0,88 / 0,92; `s04f27:p7` chỉ thấy một mặt. Sau sửa: 4,16 × 1,75 × 1,50, 64 % trong bảng, cờ E3 49 → 2, đáy − mặt đất giữ +0,09 m | Vòng 3 (P5) mở 2 Car khác; dài sau sửa 4,16 hơi lớn hơn trung vị lô khác 4,04, xem có cần hạ còn ×1,15 cho riêng chiều dài |
| Lô của tôi ở vòng 3 (lo3) | Giữ `L-NONE`, không sửa cả lô; 2 lỗi lẻ ghi phiếu | Script sau sửa không cờ lo3; Car đáy − mặt đất +0,05 m, lệch tâm 0,07 m. Mở 2 box (`box_view.py`): `s01f33:p23` Cyclist nằm trong bụi cây, ảnh không thấy người (E6 lẻ); `s03f14:p19` Car lệch tâm (+1,30; +0,49) m và đáy +0,49 m (E7 + E2 lẻ). Hai lỗi khác kiểu, khác frame, không lặp. Kiểm thêm `L-YAW` (Cyclist ngược 0,41, cao nhất 6 lô): mở 3 Cyclist lệch 165–177° so với Car gần nhất. `s03f45:p3` là box ma trong hàng cây; `s03f14:p25` bị xe gần che, không thấy hướng; `s01f33:p6` nằm cạnh bãi xe đỗ. 0/3 xác nhận quay ngược, nên không đủ điều kiện (c) của mục 4 `audit_plan.md` | Nhờ P3 thêm các box lỗi lẻ vào phiếu lỗi, cùng điểm chung: Cyclist ma trong cây hoặc bụi rào ven đường (2/5 Cyclist lo3 đã mở). Tỉ lệ "ngược" 0,41 nhiều khả năng do box ma và xe đỗ, không phải lỗi hướng cả lô |
| Một cảnh báo của script mà tôi cho là nhầm | Cờ E2 (`rule_base`) trên Pedestrian lo5 | lo5 Pedestrian đáy − mặt đất +0,49 m, nhưng điểm thấp nhất trong box cũng cao hơn mặt đất gần bằng (`s02f33:p18` đáy +1,06, điểm thấp nhất +1,50): box bám đúng vật đứng trên chỗ cao, `ground_z` lấy mặt đường thấp hơn | Luật E2 nên so đáy box với điểm thấp nhất của khối điểm, không chỉ với vòng mặt đất quanh box |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | lo3 `s03f14:p19` (Car) | lo3 sạch nên tôi định giữ nguyên mọi box, nhưng box này lệch tâm 1,30 m và nổi +0,49 m so với khối 5125 điểm | Lỗi lẻ: ghi phiếu cho đội model, không sửa cả lô vì 1 box |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: _(điền sau T7)_

## Exit ticket

_(điền sau T8)_
