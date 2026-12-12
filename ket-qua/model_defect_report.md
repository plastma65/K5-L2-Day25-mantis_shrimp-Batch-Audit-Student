# Báo cáo lỗi model · Nhóm MANTIS-SHRIMP

> P3 · cập nhật 16:20 ngày 12/12 theo `audit_log.csv` (35 lượt) và nguyên nhân gốc trong `diagnosis.json`.

## 1. Tóm tắt

6 lô pre-label 3D (LiDAR), 1 092 box. Ba lô có lỗi cả lô: **lo6 `L-Z`** (mọi class nổi ~0,45 m trên mặt đất), **lo4 `L-SIZE`** (Car co nhỏ đều ~15 %), **lo1 `L-XY`** (Cyclist lệch cùng hướng (+0,22; −0,28) m, dài 0,384 m; P2 mở 3/3 box xác nhận). lo2, lo3, lo5 không có chỉ số vượt ngưỡng trên class đủ box nên giữ `L-NONE` (lo2: P2 mở 3 box, chỉ lỗi lẻ); lo5 có Pedestrian đáy cao +0,49 m nhưng chỉ 10 box nên chỉ ghi phiếu (TK-05). Đã sửa lo6 (`dz −0,45`), lo4 (Car `× 1,176`, giữ đáy) và lo1 (Cyclist `dx −0,22, dy +0,28`); sau sửa `batch_report_sau_sua.json` hết cờ ở cả ba lô. Có box Cyclist ma trên hàng rào, gương ô tô (E6, TK-06: 5 box ở lo1, lo3), là lỗi lẻ, không phải lỗi lô. 31 box nằm ngay trên chính xe ghi (< 2,5 m) ở cả 6 lô cũng là lỗi model (TK-07). Đã dùng 35/40 lượt mở box (tới 17:05).

## 2. Lỗi theo class × khoảng cách × batch

Ô = số box có cờ / tổng box trong khoảng, kèm mã cờ chính. Nguồn: `ket-qua/flags.csv` (chạy trên `prelabel.json` gốc, **trước sửa**), khoảng cách = √(x² + y²), chỉ box ≤ 50 m.

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | 10/29 (E2 9) | 22/55 (E2 18) | 24/57 (E2 23) | flags.csv |
| lo1 | Cyclist | 7/9 (E2 7) | 23/35 (E2 21) | 8/25 (E2 7) | flags.csv; L-XY đo riêng: vectơ (+0,22; −0,28) m, 76 % cùng hướng (fix_log.csv); E2 ở đây phần lớn do vỉa hè (P2) |
| lo2 | Car | 1/17 (E2 1) | 3/17 (E2 3) | 4/27 (E2 3, E3 1) | flags.csv |
| lo2 | Cyclist | 0/3 | 5/16 (E2 4, E3 4) | 4/11 (E3 4) | flags.csv |
| lo3 | Car | 4/31 (E2 3) | 6/43 (E2 5) | 23/64 (E2 22) | flags.csv |
| lo3 | Cyclist | 4/9 (E2 4) | 5/15 (E2 5) | 6/14 (E2 6) | flags.csv |
| lo4 | Car | 17/28 (E3 15) | 24/51 (E3 18) | 24/56 (E3 15) | flags.csv; L-SIZE |
| lo4 | Cyclist | 3/4 (E2 3) | 10/16 (E2 10) | 1/10 (E2 1) | flags.csv |
| lo5 | Car | 8/29 (E2 8) | 17/36 (E2 13) | 16/58 (E2 15) | flags.csv |
| lo5 | Cyclist | 3/4 (E2 3) | 9/24 (E2 9) | 6/21 (E2 6) | flags.csv |
| lo5 | Pedestrian | 2/2 (E2 2) | 3/6 (E2 3) | 2/2 (E2 2) | flags.csv; TK-05 |
| lo6 | Car | 29/32 (E2 29) | 32/51 (E2 32) | 32/45 (E2 30) | flags.csv; L-Z |
| lo6 | Cyclist | 9/9 (E2 9) | 25/31 (E2 25) | 6/19 (E2 6) | flags.csv; L-Z |

Nhận xét (số đo):
- lo6: cờ E2 phủ 91 % Car < 15 m (29/32), gấp ~3 lần lô sạch cùng khoảng (lo3 3/31, lo2 1/17) → khớp L-Z cả lô.
- lo4: cờ E3 Car đều ở cả 3 khoảng (15–18 box mỗi khoảng); các lô khác gần như không có E3 trên Car → khớp L-SIZE theo class, không theo khoảng cách.
- Ở mọi lô, Car 30–50 m có cờ E2 nhiều hơn Car < 15 m (vd lo3 22/64 so với 3/31). *Suy luận:* xa thì mặt đất quanh box thưa điểm, `ground_z` kém tin cậy → đây là giới hạn của luật đo / model ở tầm xa, xuất hiện trên mọi lô nên **không** tính là lỗi cả lô.

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo6 | quy trình | Mọi class nâng đều: đáy − mặt đất Car +0,518 m (n=117), Cyclist +0,555 m (n=56), 5 lô kia +0,03…+0,21; mở 3 box (P1) cả 3 lơ lửng +0,56…+0,95 m. Chỉ 1 lô lệch → khâu xuất/gốc z, không phải model |
| lo4 | quy trình | Chỉ Car co: 3,54 × 1,49 × 1,27 m vs lô khác 4,04 × 1,74 × 1,50 (hệ số ~0,85), 0 % trong Bảng 4.3; mở 3 Car (P4), 2/3 box nhỏ hơn khối điểm 12–15 % |
| lo1 | cảm biến | Cyclist lệch cùng hướng (+0,22; −0,28) m, dài 0,384 m, 76 % cùng hướng (n=58; 5 lô kia 0,01–0,05 m); mở 3 Cyclist (P2) cả 3 lệch (+x, −y) 0,35–0,51 m, độ cao đúng → calib LiDAR/đổi trục của lô; sau `dx −0,22, dy +0,28` còn 0,121 m |
| lo2, lo3, lo5 | — (`L-NONE`) | Không chỉ số vượt ngưỡng trên class đủ box; lỗi lẻ ghi phiếu |
| mọi lô | model | Cờ E2 tăng theo khoảng cách ở cả 6 lô (Car 30–50 m 15–36 % ở lô sạch) — lỗi chung, không thuộc lô nào |

## 4. So với Day 24

- Day 24 là lỗi **người gán** (từng box): xóa nhầm box thật, giữ box ma (E6), bỏ sót vật xa (E5), đặt box lên cây/cột. Các lỗi này rải rác, không cùng hướng, không cùng cỡ.
- Day 25 là lỗi **pre-label của model/quy trình** theo **cả lô**: cùng một độ lệch (dz +0,45 m, hệ số 0,85, vectơ xy 0,31 m) lặp trên phần lớn box của một lô → sửa được bằng một tham số cho cả lô.
- Giống nhau: lỗi đáy box (E2) và kích thước (E3) vẫn là hai mã nhiều nhất; lỗi lẻ kiểu box ma (vd `lo6 s05f41:p22`, Cyclist nhưng ảnh chỉ thấy thân xe buýt) vẫn còn và vẫn phải soát từng box.

## 5. Chưa xem

- **lo1 vòng 3:** mở 4 Cyclist khác (2 lượt theo kế hoạch + 2 dự phòng): 3 box ma (E6), 1 box là xe hai bánh thật (`s04f15:p3`) có tâm lệch còn 0,18 m, đáy +0,12 m (box hẹp hơn vật, E3 lẻ). Bản sửa `L-XY` được **1 box thật** xác nhận, cùng 3 box vòng 2 (P2) và chỉ số script (0,384 → 0,121 m); mẫu vòng 3 nhỏ.
- **Box ma E6:** mới xem 5 box ma, chưa biết tỉ lệ trên từng lô.
- **Car lệch tâm xy ở mọi lô** (+0,03…+0,63 m, P2 đo ở lo2 `s04f12:p19`): do LiDAR chỉ quét mặt gần của xe, không phải lỗi lô; chưa đo lại bằng cách khác.
- **Pedestrian** ở lo3, lo4, lo6 (5–7 box) và **Bus** lo2 (4 box): dưới 8 box, không kết luận cả lô, chưa mở box nào.
- **Truck** lo2 (8 box trong 50 m): không có lô khác để so, chỉ so Bảng 4.3.
- **L-YAW:** cao nhất lo3 Cyclist 0,41 (n=17), dưới ngưỡng 0,45; P4 mở 3 box lo3 để kiểm, 0/3 xác nhận. Các lô khác chưa mở box để kiểm hướng.
- **lo5:** vòng 2 (P5) mở 3 box, cả 3 là box ma (E6), không box nào kiểm được đáy Car +0,14 m; vòng 3 (P1) mở 2 Car 5–30 m, cả 2 là box ma trên bụi cây dải phân cách. Đáy Car +0,14 m vẫn chưa được box thật nào kiểm; kết luận `L-NONE` dựa trên script (không chỉ số vượt ngưỡng).
- **Box trên xe ghi (TK-07):** 31 box < 2,5 m ở cả 6 lô, mới mở 2.
- **lo4 vòng 3 (P5):** 2 box rút ngẫu nhiên đều là lỗi lẻ (bụi cây E6, xe buýt sau rào E4), không kiểm được hệ số bằng box; P5 đo cả lô (n=46, không tốn lượt) thấy tỉ lệ box/khối điểm về gần khoảng lô khác → giữ `× 1,176`.
- Box > 50 m: không thuộc phạm vi đánh giá.
- Lỗi lẻ E5 (thiếu box): script không phát hiện được, chỉ thấy khi mở frame; chưa có lượt dành riêng.
