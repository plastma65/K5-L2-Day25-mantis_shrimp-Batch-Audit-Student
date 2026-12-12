# Ghi chú script · Nhóm MANTIS-SHRIMP

Người làm chủ: P2 (`duchanhdev`). Script: `src/batch_checks.py`.

Lệnh:

```sh
python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json
```

## 1. Quy tắc đo cả batch bắt được gì, với ngưỡng nào

Mỗi quy tắc chỉ kết luận trên class có ≥ 8 box trong lô (`MIN_BOXES`), theo mục 2 của
`ket-qua/audit_plan.md`. Mọi cảnh báo đều so với **ngưỡng tuyệt đối** *và* với **trung vị của
các lô còn lại** cùng class, vì lỗi chung của model thì lô nào cũng lệch như nhau.

| Quy tắc | Đo gì | Ngưỡng cảnh báo | Mã |
| --- | --- | --- | --- |
| `batch_rule_base` | trung vị đáy box (z − h/2) theo class | lệch đáy tham chiếu README > 0,25 m **và** \|đáy − `ground_z`\| > 0,30 m | `L-Z` |
| `batch_rule_size` | trung vị dài/rộng/cao, tỉ lệ box trong Bảng 4.3 | một cạnh lệch > 8 % so với lô khác **và** tỉ lệ trong bảng < 0,3 hoặc thấp hơn lô khác ≥ 0,2 | `L-SIZE` |
| `batch_rule_xy` | trung vị (tâm box − tâm điểm trong box), Cyclist + Pedestrian, box ≥ 20 điểm | độ dài > 0,2 m, cùng hướng ≥ 60 % box **và** > 1,25 × lô khác | `L-XY` |
| `batch_rule_yaw` | tỉ lệ Cyclist lệch yaw > 135° so với Car gần nhất trong 8 m | > 0,45 với ≥ 8 cặp **và** cao hơn lô khác ≥ 0,2 | `L-YAW` |

`L-YAW` chỉ là **dấu hiệu**: giao thông hai chiều cũng cho tỉ lệ cao, nên phải xem ảnh camera
ít nhất 2 box trước khi kết luận (mục 4 của kế hoạch).

## 2. Cảnh báo nhầm đã thấy (batch nào, vì sao)

Chạy trên `data/` thật ngày 12/12, cảnh báo lô: lo1 `L-XY`, lo4 `L-SIZE`, lo6 `L-Z`; lo2, lo3, lo5 `L-NONE`.

- **lo5 `L-SIZE` (đã sửa, không còn cảnh báo):** cờ dựa trên Pedestrian (n = 10, dài 0,98 m so với
  lô khác 0,80 m, chỉ 2 lô so sánh) dù Car của lo5 đạt nhất cả 6 lô (69 % trong Bảng 4.3, trung vị
  4,12 × 1,74 × 1,50 gần lô khác). Với class hiếm, 2 lô so sánh không đủ để kết luận. Đã siết: cần
  ≥ 3 lô so sánh trước khi cờ `L-SIZE`.
- **`rule_base` (E2) cờ 400 box ở cả 6 lô**, kể cả lô sạch: ngưỡng 0,3 m quá chặt cho vỉa hè và
  nền dốc. Trung vị (đáy − mặt đất) của Car bị cờ: lo4 +0,15, lo5 +0,15, lo1 +0,22, lo6 +0,60 m.
  Đây là lý do `batch_rule_base` phải so với lô khác chứ không chỉ so với 0.
- **`rule_points` (E6) cờ 50 box:** vật ở xa hoặc bị che cũng ít điểm, không phải box ma.
- **`L-YAW` không cờ lo3 dù tỉ lệ ngược 0,41** (cao nhất 6 lô, lô khác 0,13–0,37): ngưỡng nghi
  ngờ > 0,45 nên chưa báo. Đây là chỗ nghi ngờ còn mở, cần xem camera chứ không tự kết luận.
- **`L-XY` cờ lo1** với bằng chứng mạnh nhất trong các cảnh báo: Cyclist tâm box − tâm điểm
  (+0,21; −0,23) m, dài 0,31 m, 91 % box cùng hướng (n = 58), còn 5 lô kia chỉ 0,02 m. Nhưng
  Cyclist là vật mỏng nên điểm LiDAR chỉ quét mặt gần: cần mở box xác nhận trước khi kết luận.

## 3. Thứ script không bắt được và cách nhóm bù bằng cách mở box

- **E5 thiếu box** và **E6 box ma**: không quy tắc nào chứng minh được một vật có thật mà không
  có box, hay một box không có vật. `rule_points` chỉ cờ box quá ít điểm, mà vật ở xa hoặc bị
  che cũng ít điểm. Bù bằng cách mở box xem point cloud và ảnh camera.
- **E4 sai class** và **E8 occluded sai**: script không đọc được nhãn đúng, chỉ đọc được hình học.
- **E1 ngược hướng từng box lẻ**: `L-YAW` chỉ đo Cyclist so với Car gần nhất; Car ngược chiều
  trong dòng xe cùng chiều vẫn lọt.
- Lỗi cả lô chỉ trên class ít box (< 8) không bao giờ được cảnh báo, đúng như kế hoạch: ghi phiếu
  lỗi thay vì kết luận.
