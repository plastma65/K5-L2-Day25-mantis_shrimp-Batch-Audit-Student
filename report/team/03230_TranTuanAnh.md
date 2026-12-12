# Báo cáo cá nhân · Day 25 · P1 (Lead) · Trần Tuấn Anh · 03230 (MSSV 2A202603230)

Nhóm MANTIS-SHRIMP · vai P1: lead, T1, kế hoạch, vòng 1 lo1+lo2, vòng 2 lo6, vòng 3 lo5, `diagnosis.json`, khóa và nộp.

## Phiếu cá nhân (điền trước T7)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Pre-label tiết kiệm 52,5 % công so với vẽ mới, nhưng lượt sửa nhanh của tôi còn lệch Day 24 v1 nhiều hơn pre-label gốc | `s03f58`: pre → v1 công 3,8; bản tôi sửa → v1 công 4,8 (xóa nhầm 1 Car thật, giữ 4 Cyclist ma, bỏ sót Bus 12,7 m) | Xét box thiếu (E5) và xem ảnh camera trước khi xóa box xa |
| Lô của tôi ở vòng 1 (lo1, lo2) | lo1 nghi `L-XY`; lo2 chưa đủ căn cứ, nghiêng sạch | lo1 Cyclist: tâm box − tâm điểm trung vị (+0,17; −0,21) m, dài 0,27 m, 82 % cùng hướng (5 lô kia ≤ 0,2 m); lo2: đáy, tâm bình thường, kích thước lệch không cùng chiều (Car +9 %, Cyclist cao −15 %) | Vòng 2 (P2) mở 3 Cyclist lo1 nhiều điểm; lo2 mở 2 Cyclist thấp < 1,5 m và 1 Car dài > 4,6 m |
| Lô của tôi ở vòng 2 (lo6) | `L-Z`: cả lô nâng ~0,45 m; sửa `dz −0,45` cho mọi class | Đáy − mặt đất: Car +0,52, Cyclist +0,56 (lô khác +0,03…+0,21); mở 3 box: +0,57, +0,56, +0,95 m, ảnh cam01 thấy box lơ lửng trên nóc xe | Vòng 3 (P2) mở 2 box khác; `s05f41:p22` (Cyclist) trên ảnh chỉ thấy thân xe buýt, nghi E6 lẻ |
| Lô của tôi ở vòng 3 (lo5) | Giữ `L-NONE`; 2 box mở đều là box ma lẻ (E6), không phải lỗi cả lô | Rút ngẫu nhiên 2 Car thật 5–30 m (`s01f40:p11`, `s05f19:p9`): khối điểm chỉ cao 0,93–0,96 m, ảnh camera là bụi cây dải phân cách. Tỉ lệ Car có khối điểm < 1,1 m: lo5 0,09, lô khác 0–0,13 | Ghi lỗi chung của model (Car/Cyclist đặt lên cây, bụi) vào báo cáo lỗi model; đáy +0,14 m chưa kiểm được trên box thật |
| Một cảnh báo của script mà tôi cho là nhầm | Cờ `L-Z` của luật mẫu ở lo1, lo3, lo4 | Luật mẫu so đáy với tham chiếu README cố định; lo1 Cyclist −1,18 so với −1,56 nhưng so với mặt đất quanh box chỉ +0,21 m (vỉa hè) | Thêm điều kiện so với `ground_z` (ghi ở mục 5 `audit_plan.md`) |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | T1 `s03f58` `pp_id` 6 (Cyclist) | Tôi giữ vì đáy gần nền trong 2 m, nhưng khối điểm lên tới z = 1,79 m, Day 24 v1 xóa (box đặt lên cây/cột) | Đo chiều cao khối điểm, không chỉ đo đáy |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: tôi **đổi** cách chấm box. Ở vòng 1–2 tôi coi box có nhiều điểm LiDAR và đáy sát mặt đất là box đúng; khi chấm QC 22 box lo1, lo2 tôi thấy 14 box là box ma (E6) dù vẫn có điểm, ví dụ `lo1 s01f59:p1` có 157 điểm nhưng khối điểm là cột cao 2,39 m, còn `lo2 s04f12:p4` có 866 điểm trên tường công trình. Từ đó tôi đo thêm chiều cao đỉnh khối điểm và luôn xem ảnh camera. Tôi **còn phân vân** về bản sửa `L-XY` lo1: số đo cả lô rõ (lệch 0,384 → 0,121 m, 5 lô kia 0,01–0,05 m), nhưng sau sửa mới có 2 box Cyclist thật được xác nhận (vòng 3 và QC `s03f21:p25` lệch (+0,03; −0,09) m), vì phần lớn box mở ra là box ma. Nếu còn lượt (nhóm dư 5/40), tôi sẽ mở thêm 3 Cyclist lo1 có ≥ 80 điểm.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?** Lỗi cả lô là cùng một độ lệch lặp lại trên phần lớn box của một lô và tách hẳn khỏi các lô khác; lỗi một box chỉ là vài box lẻ. Ví dụ `L-Z` ở lo6: trung vị (đáy box − mặt đất quanh box) của Car là +0,518 m trên 117 box, Cyclist +0,555 m trên 56 box, trong khi 5 lô còn lại chỉ +0,03…+0,21 m. Ai chạy lại `batch_checks.py` (luật `batch_rule_base`) trên `data/lo6` sẽ thấy cùng số.
2. **Bằng chứng giữ hay hoàn tác một phép sửa?** Giữ khi chỉ số cả lô về bằng mức các lô khác mà không làm chỉ số khác xấu đi. lo6 sau `dz −0,45`: Car +0,518 → +0,068 m, Cyclist +0,555 → +0,105 m, cờ E2 135 → 73, hết cờ `L-Z`. Xác minh bằng cách mở ít nhất 2 box **khác** 3 box đã dùng để đo (vòng 3), ghi `opened=Y` trong `audit_log.csv`; box nào sau sửa bị chìm xuống dưới mặt đất > 0,3 m thì hoàn tác.
3. **Lô sau sửa chỉ còn 7 box đủ điều kiện QC?** Xem hết 7 box, chọn **Hold** và giữ Hold đến lúc nộp; ghi `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"` trong `diagnosis.json` của lô đó, kèm `root_cause`, và ghi số box thực tế, lý do vào `decision.md`.
