# Báo cáo cá nhân · Day 25 · P5 (Thành viên 5) · Hoàng Mạnh Hùng · 04046

Nhóm MANTIS-SHRIMP · vai P5: nhắc giờ, đổi vòng, soát tên tệp, slide `present.pdf`; cùng P1 làm T1 (`prelabel_report.md`); giữ task lo6; vòng 1 lo6, vòng 2 lo5, vòng 3 lo4.

## Phiếu cá nhân (điền trước T7)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Pre-label tiết kiệm công nhưng không được sửa vội: tiết kiệm 52,5 % so với vẽ mới, còn lượt sửa nhanh của nhóm lại làm tệ hơn | `s03f58`: pre-label → Day 24 v1 công 3,8 (vẽ mới 8); bản nhóm sửa → v1 công 4,8. 3/3 Car < 16 m không cần sửa; 5/5 Cyclist bị Day 24 xóa hoặc sửa; Bus 12,7 m không có box (E5) | Ở 6 lô, chú ý Cyclist và box xa; không xóa Car xa chỉ vì ít điểm khi chưa xem camera |
| Lô của tôi ở vòng 1 (lo6) | `L-Z` trên cả lô: box bị nâng ~0,5 m | `batch_report.json`: Car đáy − mặt đất trung vị +0,518 m (n = 117), Cyclist +0,555 m (n = 56); 5 lô kia +0,03…+0,21 m. Đáy Car −1,23 so với trung vị lô khác −1,70 (lệch +0,47 m), Cyclist −0,89 so với −1,44 (+0,55 m): hai class lệch cùng chiều, cùng cỡ nên không phải do vỉa hè | Vòng 2 (P1) mở 3 box xem side view; đề xuất `dz` ≈ −0,47…−0,50 theo trung vị lô khác (P1 chọn −0,45 sau khi quét) |
| Lô của tôi ở vòng 2 (lo5) | Giữ `L-NONE`: 0/3 box cho thấy lỗi cả lô; cả 3 là box ma lẻ (E6), không sửa cả lô | Mở 3 box bằng `scripts/box_view.py` (LiDAR + ảnh, P3 đồng ý, 3 lượt). 2 Car rút ngẫu nhiên trong 65 Car < 30 m (seed `MANTIS-SHRIMP`) đều nằm **trên chính xe ghi**: `s02f33:p17` cách cảm biến 0,4 m, 588 điểm, khối điểm 2,61 × 1,22 × 0,74 m; `s04f58:p11` cách 1,1 m, khối điểm 1,28 × 2,55 × 0,44 m; không camera nào thấy. Đếm cả 6 lô: 31 box < 2,5 m (5–7 mỗi lô) → lỗi model, không phải lỗi lô (nháp TK-07 gửi P3). `s02f33:p18` Pedestrian: đáy +1,06 m, khối điểm 0,39 × 0,39 × 1,26 m, ảnh cam05 là thân cây/cột sau hàng rào, không có người (khớp TK-05) | Đáy Car +0,14 m **chưa kiểm** bằng box thật: 2 Car rút được là box ma. Vòng 3 (P1) đã rút lại 2 Car 5–30 m ≥ 100 điểm (`s01f40:p11`, `s05f19:p9`) nhưng cả 2 cũng là box ma trên bụi cây: 5/5 box mở ở lo5 là lỗi lẻ, đáy +0,14 m vẫn chỉ dựa số đo cả lô (tỉ lệ Car khối điểm thấp 0,09, lô khác 0–0,13). Đề xuất P1 ghi "thay đổi": vòng 2 lo5 lấy 1 Pedestrian theo đề nghị của P4 thay cho Car ngẫu nhiên thứ ba |
| Lô của tôi ở vòng 3 (lo4) | Giữ `scale 1,176 keep-base`, không cần hạ riêng chiều dài | Mở 2 Car rút ngẫu nhiên (seed `MANTIS-SHRIMP`, 71 Car 2,5–30 m chưa mở) trên `lo4_fixed.json`, 2 lượt: `s03f52:p13` là box ma trên bụi cây (ảnh cam05), `s04f07:p10` chỉ 38 điểm, nằm trên thân xe buýt sau rào → **cả 2 không đo được hệ số**. Bù bằng đo cả lô, không tốn lượt (`local/size_vs_points.py`, Car 3–25 m ≥ 150 điểm, n = 46): box/khối điểm dài 1,03 → **1,20**, rộng 0,95 → **1,11**, đỉnh box − đỉnh điểm −0,14 → **+0,09 m**; 5 lô kia 1,15–1,29 / 1,10–1,20 / +0,03…+0,10 m | lo4 sau sửa nằm trong khoảng lô sạch ở cả 3 chỉ số, nên dài 4,16 không phải phóng quá tay. Chưa kiểm: không có box mở nào xác nhận trực tiếp sau sửa (hai box rút được là lỗi lẻ); P4 có thể chọn 1 Car nhiều điểm khi QC lo4 |
| Một cảnh báo của script mà tôi cho là nhầm | `rule_base` (E2) cờ box ở cả 6 lô, kể cả lô sạch | 400 cờ E2; trung vị đáy − mặt đất của Car bị cờ ở lo4, lo5 chỉ +0,15 m (vỉa hè, nền dốc), lo6 mới +0,60 m | Chỉ kết luận `L-Z` khi lô lệch rõ hơn lô khác (điều kiện thêm ở mục 5 `audit_plan.md`), không đếm cờ E2 |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | T1 `s03f58` `p7` (`pp_id` 6, Cyclist) | Đáy gần nền trong 2 m nên định giữ, nhưng khối điểm cao tới z = 1,79 m: box đặt lên cây/cột; Day 24 v1 xóa | Đo chiều cao khối điểm, không chỉ đo đáy |

Soát chéo khi làm vai P5 (12/12):

- `batch_report_sau_sua.json` vẫn ghi lo4 `L-SIZE` với Car 3,54 × 1,49 × 1,27, tức số **trước** sửa: tệp được chạy trước khi có `lo4_fixed.json`. Cần chạy lại `python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json` trên máy chung trước khi khóa (báo P1, P2). → Đã chạy lại (commit P1): lo4 hết `L-SIZE`, lo6 hết `L-Z`.
- Vòng 2 lo5 phát hiện box Car trên chính xe ghi ở cả 6 lô (31 box < 2,5 m tính từ cảm biến), chưa có trong `model_defect_report.md`: nháp phiếu TK-07 gửi P3. Day 24 cũng có: pre-label `r0` có 19 box Car < 2,5 m ở 4/5 phần việc, cả 19 bị xóa ngay vòng 1 nhưng không ghi mã lỗi nào.

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: _(điền sau T7)_

## Exit ticket

_(bản nháp, chốt sau T8)_

1. **Lỗi cả lô khác lỗi một box thế nào?** Lỗi một box là vài box lẻ sai, lô nào của model cũng có; lỗi cả lô là cùng một độ lệch lặp lại trên gần hết một class của một lô và tách hẳn khỏi các lô khác. Ví dụ `L-SIZE` ở lo4: trung vị Car 3,54 × 1,49 × 1,27 m trên 135 box, **0 %** box nằm trong Bảng 4.3, trong khi 5 lô kia 4,04 × 1,74 × 1,50 m và 51–69 % trong bảng; Cyclist, Pedestrian của lo4 vẫn bình thường. Ai chạy `batch_rule_size` trên `data/lo4` sẽ thấy cùng số.
2. **Bằng chứng giữ hay hoàn tác một phép sửa?** Giữ khi chỉ số cả lô về bằng mức lô khác mà chỉ số khác không xấu đi. lo4 sau `--scale 1,176 --keep-base` cho Car: tỉ lệ trong Bảng 4.3 0 % → 64 %, cờ E3 49 → 2, đáy − mặt đất +0,091 → +0,094 m (không đổi nhờ giữ đáy). Xác minh: mở 2 Car **khác** 3 box đã đo ở vòng 2, so box với khối điểm; nếu box sau sửa lớn hơn khối điểm rõ (> 0,2 m một cạnh) ở cả 2 box thì hạ hệ số hoặc hoàn tác, và chạy lại `batch_report_sau_sua.json`.
3. **Lô sau sửa chỉ còn 7 box đủ điều kiện QC?** QC hết 7 box, chọn **Hold**, ghi `"qc_shortfall"` (số box thực tế và lý do) cùng `root_cause` trong `diagnosis.json` của lô đó, và ghi lại trong `decision.md`.
