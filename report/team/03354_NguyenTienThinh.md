# Báo cáo cá nhân · Day 25 · P3 (Nhật ký) · Nguyễn Tiến Thịnh · 03354

Nhóm MANTIS-SHRIMP · vai P3: nhật ký `audit_log.csv`, `fix_log.csv`, sổ ngân sách 40 lượt, `model_defect_report.md`, phiếu lỗi; vòng 1 lo4, vòng 2 lo3, vòng 3 lo1 + lo2.

## Phiếu cá nhân (điền trước T7)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Sửa pre-label rẻ hơn vẽ mới, nhưng một lượt sửa nhanh chỉ dựa LiDAR là chưa đủ | `s03f58`: pre-label → Day 24 v1 công 3,8 so với vẽ mới 8 (tiết kiệm 52,5 %); bản sửa nhanh của nhóm → v1 còn 4,8 | Xem ảnh camera trước khi xoá hoặc giữ box; soát vật bị thiếu (Bus 12,7 m, E5) |
| Lô của tôi ở vòng 1 (lo4) | Nghi `L-SIZE` trên Car | Car 3,54 × 1,49 × 1,27 m, nhỏ hơn các lô khác 12–15 %; 0 % trong Bảng 4.3 (lô khác 51–69 %); Cyclist bình thường | Vòng 2 (P4) mở 3 Car gần, thử scale 1,176 giữ đáy → P4 xác nhận 2/3, sau sửa 64 % trong bảng, hết L-SIZE |
| Lô của tôi ở vòng 2 (lo3) | `L-NONE`, không sửa | Script: Car 4,02 × 1,74 × 1,50 (lệch ≤ 1 %), đáy − mặt đất +0,049. Mở 3 box: `s03f14:p19` xe thật nhưng đáy nổi +0,49 m (E2); `s01f33:p3` box trên không, không có người đi xe (E6); `s03f14:p10` OK. Hai lỗi khác kiểu → lỗi lẻ | Vòng 3 lo3 (P4) mở 2 box khác |
| Lô của tôi ở vòng 3 (lo1, lo2) | lo2: giữ `L-NONE`. lo1: giữ sửa `L-XY`; vòng 3 có 1 box thật xác nhận | lo2: `s02f22:p19`, `s01f44:p10` đáy +0,23 / +0,03 m, OK. lo1: `s05f39:p31` (hàng rào), `s01f59:p25` (gương ô tô), `s05f39:p39` (cây) đều là box ma E6; `s04f15:p3` xe hai bánh thật, tâm lệch 0,18 m, box hẹp hơn vật (E3) | Đội model lọc box Cyclist ma ở lo1; khi QC soát thêm Cyclist lo1 |
| Một cảnh báo của script mà tôi cho là nhầm | Cờ `L-Z` của luật mẫu ở lo3 | Luật mẫu so đáy với mốc README; so với mặt đất quanh box thì lo3 thấp nhất các lô (Car +0,049 m) | Dùng thêm điều kiện `ground_z` (mục 5 `audit_plan.md`) |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | lo1 `s05f39:p31` (`pp_id` 983, Cyclist) | Sau sửa, tâm box chỉ lệch tâm điểm 0,10 m nên trên số trông đúng; ảnh cho thấy box nằm trên hàng rào → E6, phải xoá | Số khớp điểm chưa đủ, phải xem ảnh vật trong box |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: Tôi đổi cách xác minh: không còn coi box khớp điểm LiDAR là box đúng, phải xem ảnh, vì `lo1 s05f39:p39` chỉ lệch tâm 0,07 m nhưng là cây. Tôi vẫn phân vân về bản sửa `L-XY` của lo1: ở vòng 3 chỉ 1/4 box Cyclist tôi mở là xe thật, nên mẫu xác nhận còn nhỏ.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?** Lỗi cả lô là cùng một độ lệch lặp lại trên phần lớn box của một lô và tách hẳn khỏi các lô khác. Ví dụ `L-SIZE` ở lo4: trung vị Car 3,54 × 1,49 × 1,27 m trên 135 box, 0 % trong Bảng 4.3, trong khi 5 lô còn lại là 4,04 × 1,74 × 1,50 m, 51–69 % trong bảng; Cyclist cùng lô thì bình thường. Lỗi một box chỉ là vài box lẻ, ví dụ Pedestrian lo5 đáy cao +0,49 m nhưng chỉ có 10 box → ghi phiếu TK-05, không đổi kết luận lô. Ai chạy lại `batch_checks.py` (luật `batch_rule_size`) trên `data/lo4` sẽ thấy cùng số.
2. **Bằng chứng giữ hay hoàn tác một phép sửa?** Giữ khi chỉ số cả lô về mức các lô khác mà chỉ số khác không xấu đi. lo4 sau scale Car × 1,176 giữ đáy: 3,54 × 1,49 × 1,27 → 4,16 × 1,75 × 1,50 m, Bảng 4.3 0 % → 64 %, cờ E3 49 → 2, đáy − mặt đất +0,091 → +0,094 m (không đổi). Xác minh bằng 2 box Car **khác** 3 box đã mở ở vòng 2, ghi `pass=3`, `opened=Y` trong `audit_log.csv`; nếu box sau sửa to hơn khối điểm rõ rệt thì hoàn tác.
3. **Lô sau sửa chỉ còn 7 box đủ điều kiện QC?** Xem hết 7 box, chọn **Hold** và giữ đến lúc nộp; ghi `qc_shortfall` (số box thực tế, lý do) và `root_cause` của lô đó trong `diagnosis.json`, đồng thời ghi lý do vào `decision.md`.
