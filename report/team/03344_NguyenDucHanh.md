# Báo cáo cá nhân · Day 25 · P2 (Script) · Nguyễn Đức Hạnh · 03344 (MSSV 2A202603344)

Nhóm MANTIS-SHRIMP · vai P2: Script (`src/batch_checks.py`, `batch_report*.json`, `flags.csv`,
`script_note.md`, `fix_lot.py`); giữ task lo3. Vòng 1 lo3, vòng 2 lo1 + lo2, vòng 3 lo6.

## Phiếu cá nhân (điền trước T7)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Không đo T1 (P1, P5 làm); dùng kết quả `prelabel_report.md`: sửa pre-label tốn 0,8 công so với vẽ mới 8, tiết kiệm 52,5 % | Cùng bản v1 Day 24 thì pre-label còn lệch 3,8 công; nhóm sửa nhanh xong lại còn 4,8 công | Khi viết luật, đừng tin hẳn kích thước model: Bảng 4.3 không phải ranh giới tuyệt đối |
| Lô của tôi ở vòng 1 (lo3) | Nghiêng `L-NONE`; chưa đủ căn cứ cho lỗi cả lô | Car (n = 138): đáy −1,72 so với tham chiếu −1,74 (lệch 0,02) và − mặt đất +0,05 m; 61 % trong Bảng 4.3 (cao thứ 2); tâm box − tâm điểm 0,02 m. Cyclist (n = 38): đáy +0,07 m, lệch tâm 0,02 m. Còn nghi `L-YAW`: tỉ lệ Cyclist ngược 0,41 (cao nhất 6 lô, lô khác 0,13–0,37) nhưng dưới ngưỡng 0,45 và chỉ 17 cặp | Vòng 2 (P1) mở 3 box, trong đó 2 Cyclist ở lo3 để xem ảnh camera xác nhận ngược hướng hay chỉ là giao thông hai chiều |
| Lô của tôi ở vòng 2 (lo1, lo2) | Chưa làm: cần mở box trong CVAT | lo1 bị cờ `L-XY` (Cyclist lệch tâm điểm 0,31 m, 91 % cùng hướng, n = 58; lô khác 0,02 m); lo2 `L-NONE` (Car đáy −1,75, lệch 0,01) | Hỏi P3 còn bao nhiêu lượt trước khi mở; ưu tiên 2 Cyclist lo1 |
| Lô của tôi ở vòng 3 (lo6) | Xác minh sau sửa của P1 (`dz` −0,45): báo cáo sau sửa đã hết cờ `L-Z` | Car +0,518 → +0,068 m, Cyclist +0,555 → +0,105 m; `batch_report_sau_sua.json` ghi lo6 `L-NONE` | Mở 2 box khác box vòng 2 (2 box khác) để xác minh bằng mắt |
| Một cảnh báo của script mà tôi cho là nhầm | lo5 `L-SIZE` là cảnh báo nhầm (dựa trên Pedestrian, chỉ 2 lô so sánh) | Pedestrian lo5 dài 0,98 m so với 0,80 m của lô khác, nhưng Car lo5 lại đạt nhất cả 6 lô: 69 % trong Bảng 4.3, trung vị 4,12 × 1,74 × 1,50 | Đã siết luật: cần ≥ 3 lô so sánh mới cờ `L-SIZE`; lo5 giờ `L-NONE` |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | _(điền sau vòng 2)_ | | |

## Việc đã làm được trên máy này

- Viết thêm 3 quy tắc lô `batch_rule_size`, `batch_rule_xy`, `batch_rule_yaw`, siết `batch_rule_base`
  theo mục 5 của `audit_plan.md`; mọi quy tắc so cả ngưỡng tuyệt đối lẫn trung vị các lô khác.
- `lot_stats` / `peer_stats` đọc `prelabel.json` của 5 lô còn lại (có cache), tôn trọng `--fixed`
  để báo cáo sau sửa so với bản đã sửa của các lô khác.
- Lô sạch cũng giữ `evidence`: phán quyết `L-NONE` cũng là một kết luận cần số.
- Thử bằng dữ liệu giả (`local/make_fake_data.py`, không nộp) có cài lỗi `L-Z`, `L-SIZE`, `L-XY`:
  script bắt đúng các lô đó và không cờ lô sạch; thử cả lô 2 box và lô thiếu Pedestrian, không crash.
- Chạy trên data thật (sau khi mở gói bằng mật khẩu Coach): `ket-qua/batch_report.json` và
  `batch_report_sau_sua.json` đủ 6 lô; `ket-qua/flags.csv` 516 cờ box; `python -m labkit
  --checkpoint script --data data` đạt. Kết quả lô: lo1 `L-XY`, lo4 `L-SIZE`, lo6 `L-Z`
  (sau sửa `dz` −0,45 thành `L-NONE`), lo2/lo3/lo5 `L-NONE`.
- Tạo task CVAT lo3: `D25-MANTIS-SHRIMP-lo3` = task 78, đẩy 183 cuboid (183 có `pp_id`/`pp_score`/`warn`).
- Môi trường: cài `cvat-sdk==2.83.0` cho khớp CVAT 2.83.0; `check_setup.py --data data
  --cvat-url http://localhost:8080` báo "Sẵn sàng".

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?** Lỗi cả lô là cùng một kiểu lỗi lặp trên cả class ở một
   lô, nên phải so được với lô khác và sửa bằng một phép biến đổi. Ví dụ `L-Z` ở lo6: trung vị đáy
   Car −1,19 m so với đáy tham chiếu −1,74 m (lệch 0,55 m) và đáy − mặt đất +0,61 m, trong khi 5 lô
   kia chỉ +0,03…+0,21 m. Một box lơ lửng thì chỉ là E2 lẻ và ghi phiếu lỗi.
2. **Sau một phép sửa, bằng chứng nào để giữ hay hoàn tác?** Giữ khi chỉ số phải về trong ngưỡng
   và 2 box mở lại xác nhận. Ví dụ lo6 sau `dz` −0,45: Car +0,518 → +0,068 m, Cyclist +0,555 →
   +0,105 m, hết cờ `L-Z`; hoàn tác nếu chỉ số xấu đi.
3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC?** Chọn **Hold**, ghi `qc_shortfall` trong
   `diagnosis.json` (ví dụ "Còn 7 box trong bán kính 50 m sau sửa"), giữ Hold đến lúc nộp.
