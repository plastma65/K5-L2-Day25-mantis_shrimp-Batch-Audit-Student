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

<!-- cần lần chạy trên data thật để điền số: (lô, giá trị, vì sao nhầm) -->

## 3. Thứ script không bắt được và cách nhóm bù bằng cách mở box

- **E5 thiếu box** và **E6 box ma**: không quy tắc nào chứng minh được một vật có thật mà không
  có box, hay một box không có vật. `rule_points` chỉ cờ box quá ít điểm, mà vật ở xa hoặc bị
  che cũng ít điểm. Bù bằng cách mở box xem point cloud và ảnh camera.
- **E4 sai class** và **E8 occluded sai**: script không đọc được nhãn đúng, chỉ đọc được hình học.
- **E1 ngược hướng từng box lẻ**: `L-YAW` chỉ đo Cyclist so với Car gần nhất; Car ngược chiều
  trong dòng xe cùng chiều vẫn lọt.
- Lỗi cả lô chỉ trên class ít box (< 8) không bao giờ được cảnh báo, đúng như kế hoạch: ghi phiếu
  lỗi thay vì kết luận.
