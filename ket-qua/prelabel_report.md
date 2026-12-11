# Pre-label có tiết kiệm công không · Nhóm MANTIS-SHRIMP

Người làm: P1, P5 · Frame Day 24 đã đo: `s03f58` (phần L2 của nhóm Day 24) · pre-label: PointPillars Day 14 (`pp_L2.json` của Day 24, cắt còn frame này, 13 box) · task CVAT 52, job 52.

Bản đối chiếu: nhãn **Day 24 v1** = snapshot `r2_L2_K2.csv` (theo SUBMISSION Day 24: "Bản nhãn v1 là tập `r2_L<n>_K2.csv`"; commit `088cf8b`), lưu thành `local/day24_v1.csv`. Lúc làm T1 v1 chưa có nên đo tạm với `r1_L2_K1.csv`; ngày 12/12 đã chạy lại hai lệnh có v1. Ở frame này v1 khác `r1_L2_K1` ba chỗ: Car `pp_id` 7 quay yaw 180° (1,576 → 4,723), Bus hẹp lại (w 3,44 → 2,79) và quay yaw 180°.

```sh
python scripts/prelabel.py cost local/t1_pre.csv local/t1_final.csv --frame s03f58
python scripts/prelabel.py cost local/t1_pre.csv local/day24_v1.csv --frame s03f58
python scripts/prelabel.py cost local/t1_final.csv local/day24_v1.csv --frame s03f58
```

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa | 11 | 1 | 1 | 0 | 0,8 |
| pre-label → Day 24 v1 | 5 | 2 | 6 | 1 | 3,8 |
| bản bạn sửa → Day 24 v1 | 4 | 2 | 6 | 2 | 4,8 |

Vẽ mới toàn bộ tốn 1 × số box: 8 cho bản Day 24 (8 box). Sửa pre-label tiết kiệm được **52,5 %** (3,8 thay vì 8; bản đo tạm với `r1_L2_K1` là 3,3 / 58,8 %). Nhưng lượt sửa nhanh của nhóm (10 box đầu theo `pp_id`, chỉ dựa trên điểm LiDAR, kích thước và mặt đất, 0,8 công) **chưa đủ**: sau khi sửa vẫn còn 4,8 công so với Day 24, còn **nhiều hơn** pre-label gốc (3,8). Lý do:

- Nhóm xóa `pp_id` 7 (Car 39,8 m, 30 điểm, ngoài Bảng 4.3) vì nghi box ma, nhưng Day 24 giữ box này là xe thật (v1 chỉ quay hướng 180°) → xóa nhầm, Day 24 phải thêm lại (+1).
- Nhóm sửa `pp_id` 4 (Car 21,8 m) từ 3,52 × 1,62 lên 3,80 × 1,70 theo Bảng 4.3, nhưng Day 24 giữ nguyên kích thước gốc → phép sửa thành một lần sửa nữa (+0,5). Xe nhỏ có thật, Bảng 4.3 không phải ranh giới tuyệt đối.
- Day 24 xóa 4 Cyclist (`pp_id` 6, 8, 9, 10) mà nhóm giữ. Nhóm đo đáy so với nền **trong vòng 2 m** quanh box (vỉa hè, lệch 0,15–0,30 m) nên coi là đạt; `checks.py` đo với mặt đường và cờ E2. Khối điểm của `pp_id` 6 lên tới z = 1,79 m, cao hơn hẳn một người đi xe: dấu hiệu box đặt lên cây/cột mà nhóm đã bỏ qua.
- Day 24 có một **Bus dài 12,7 m ở 22,9 m** mà model không ra box (E5). Car `pp_id` 5 (bị Day 24 xóa) nằm cách tâm xe buýt 5,4 m, không chồng lên box Bus: model có thể đã thấy một phần xe buýt nhưng đặt sai chỗ và sai class. Nhóm không xét box bị thiếu nên bỏ sót.

Một lỗi `checks.py` bắt được: `R_DAY` (E2, đáy box lơ lửng) và `R_LECH` (E7) cờ đúng ba Cyclist `p7`, `p9`, `p10` (`pp_id` 6, 8, 9), cả ba bị Day 24 xóa; `R_TRUC` (E1) cờ `p13`, Day 24 cũng sửa yaw box này 15°. Tổng 10 cờ trên 6 box (`p6`, `p7`, `p9`, `p10`, `p12`, `p13`), cả 6 box đều bị Day 24 xóa hoặc sửa: không có cảnh báo nhầm trên frame này.

Một lỗi nó bỏ sót: không có luật nào bắt **thiếu box** (E5): xe buýt 12,7 m không có box nào. `p11` (Cyclist 25,4 m, bị xóa ở Day 24) cũng không có cờ.

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---|---|
| s03f58 | p4 (`pp_id` 3) | Car | 0,876 | 6,6 m, 1270 điểm, đáy −1,61 so với mặt đất −1,75; Day 24 giữ nguyên |
| s03f58 | p3 (`pp_id` 2) | Car | 0,922 | 9,5 m, 966 điểm, đáy −1,71 so với mặt đất −1,77; Day 24 giữ nguyên |
| s03f58 | p1 (`pp_id` 0) | Car | 0,950 | 15,0 m, 697 điểm, 4,18 × 1,83 × 1,56 trong Bảng 4.3; Day 24 giữ nguyên |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---|---|
| s03f58 | p7 (`pp_id` 6) | Cyclist | 0,720 | khối điểm lên tới z = 1,79 m, cao hơn người đi xe; `checks.py` cờ E2 + E7; Day 24 xóa |
| s03f58 | p6 (`pp_id` 5) | Car | 0,741 | cách tâm xe buýt bị bỏ sót 5,4 m, `checks.py` cờ E7; Day 24 xóa |
| s03f58 | p13 (`pp_id` 12) | Cyclist | 0,538 | `checks.py` cờ E1 (`R_TRUC`) và E7; Day 24 sửa yaw 15° và đáy +0,20 m |

Tôi tin model ở **Car gần (< 16 m, trên vài trăm điểm)**: 3/3 box Car dưới 16 m (`pp_id` 0, 2, 3) không cần sửa. Tôi không tin model ở **Cyclist và vật lớn hiếm gặp (Bus)**: 5/5 Cyclist bị Day 24 xóa (4) hoặc sửa (1), và xe buýt 12,7 m không có box. Với Car xa (> 35 m, < 100 điểm), số điểm ít chưa đủ để kết luận box ma; cần xem ảnh camera trước khi xóa.
