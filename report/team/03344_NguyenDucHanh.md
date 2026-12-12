# Báo cáo cá nhân · Day 25 · P2 (Script) · Nguyễn Đức Hạnh · 03344 (MSSV 2A202603344)

Nhóm MANTIS-SHRIMP · vai P2: Script (`src/batch_checks.py`, `batch_report*.json`, `flags.csv`,
`script_note.md`, `fix_lot.py`); giữ task lo3. Vòng 1 lo3, vòng 2 lo1 + lo2, vòng 3 lo6.

## Phiếu cá nhân (điền trước T7)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Không đo T1 (P1, P5 làm); dùng kết quả `prelabel_report.md`: sửa pre-label tốn 0,8 công so với vẽ mới 8, tiết kiệm 52,5 % | Cùng bản v1 Day 24 thì pre-label còn lệch 3,8 công; nhóm sửa nhanh xong lại còn 4,8 công | Khi viết luật, đừng tin hẳn kích thước model: Bảng 4.3 không phải ranh giới tuyệt đối |
| Lô của tôi ở vòng 1 (lo3) | Chưa kết luận: chờ `batch_report.json` chạy trên data thật | Script chạy được trên data giả; phần data thật cần mở gói | Chạy `batch_checks.py` trên `data/` rồi đọc `evidence` của lo3 |
| Lô của tôi ở vòng 2 (lo1, lo2) | Chưa làm: cần mở box trong CVAT | Ngân sách 3 box mỗi lô ở vòng 2 | Hỏi P3 còn bao nhiêu lượt trước khi mở |
| Lô của tôi ở vòng 3 (lo6) | Chưa làm: xác minh sau sửa của P1 (`dz` −0,45) | `fix_log.csv` ghi Car +0,518 → +0,068 m, Cyclist +0,555 → +0,105 m | Mở 2 box khác box vòng 2 để xác minh |
| Một cảnh báo của script mà tôi cho là nhầm | Trên data giả: `L-XY` từng cờ cả lô sạch vì mọi box đều lệch tâm điểm cùng một chiều (bias của model) | Ví dụ lo2, lo3, lo5 sạch vẫn bị cờ khi chỉ so với 0 | Đã sửa: so thêm với trung vị các lô còn lại (tỉ lệ, không phải hiệu số tuyệt đối) |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | _(điền sau vòng 2)_ | | |

## Việc đã làm được trên máy này

- Viết thêm 3 quy tắc lô `batch_rule_size`, `batch_rule_xy`, `batch_rule_yaw`, siết `batch_rule_base`
  theo mục 5 của `audit_plan.md`; mọi quy tắc so cả ngưỡng tuyệt đối lẫn trung vị các lô khác.
- `lot_stats` / `peer_stats` đọc `prelabel.json` của 5 lô còn lại (có cache), tôn trọng `--fixed`
  để báo cáo sau sửa so với bản đã sửa của các lô khác.
- Lô sạch cũng giữ `evidence`: phán quyết `L-NONE` cũng là một kết luận cần số.
- Thử bằng dữ liệu giả (`local/make_fake_data.py`, không nộp) có cài lỗi `L-Z`, `L-SIZE`, `L-XY`:
  script bắt đúng các lô đó và không cờ lô sạch; thử cả lô 2 box và lô thiếu Pedestrian, không crash.
- Chưa chạy được trên data thật: máy này chưa có `data/` (gói `d25-lots.enc` đã tải đủ
  163 952 712 byte nhưng cần mật khẩu của Coach để mở).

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
