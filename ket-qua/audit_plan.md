# Kế hoạch kiểm định · Nhóm MANTIS-SHRIMP

Viết lúc T2, trước khi xem từng box. Chỉ dùng số box theo class và danh sách frame (`python check_setup.py --data data --counts`). Seed rút mẫu và rút QC: `MANTIS-SHRIMP`.

Số box theo class (từ `--counts`, chưa lọc bán kính 50 m):

| Lô | Car | Truck | Bus | Cyclist | Pedestrian | Tổng | Số frame |
|---|---:|---:|---:|---:|---:|---:|---:|
| lo1 | 142 | 0 | 0 | 69 | 9 | 220 | 6 |
| lo2 | 82 | 11 | 4 | 34 | 14 | 145 | 6 |
| lo3 | 138 | 0 | 0 | 38 | 7 | 183 | 6 |
| lo4 | 135 | 0 | 0 | 30 | 5 | 170 | 6 |
| lo5 | 123 | 0 | 0 | 49 | 10 | 182 | 6 |
| lo6 | 128 | 0 | 0 | 59 | 5 | 192 | 6 |

Class "đủ box" = có ≥ 8 box trong bán kính 50 m ở lô đó. Chỉ kết luận lỗi cả lô trên class đủ box; class dưới 8 box chỉ ghi phiếu lỗi.

Nhận xét từ số đếm:

- **Car** (82–142 box/lô) và **Cyclist** (30–69) đủ box ở cả 6 lô → hai class chính để so giữa các lô.
- **Pedestrian** chỉ đủ ở lo1, lo2, lo5 (nếu vẫn ≥ 8 sau khi lọc 50 m); lo3, lo4, lo6 có 5–7 box → không kết luận lỗi cả lô trên Pedestrian ở các lô này.
- **Truck** (11) và **Bus** (4) chỉ có ở lo2 → không có lô khác để so; Truck chỉ so với Bảng 4.3 và đáy tham chiếu, Bus chỉ ghi phiếu lỗi.
- lo2 khác hẳn về thành phần (ít Car nhất, có Truck/Bus) → khi so lo2 với lô khác chỉ dùng số theo từng class, không dùng tỉ lệ gộp cả lô.

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

Mỗi lô có thể có một lỗi cả lô, và **có thể có lô sạch**. Mặc định coi mỗi lô là `L-NONE` cho tới khi đủ điều kiện ở mục 4.

- **H1 · `L-Z`:** có lô mà Car (hoặc class đủ box khác) bị nâng hoặc hạ đều, vì model/khâu xuất ghi sai gốc z. Bác bỏ nếu ở mọi lô, |trung vị đáy box − đáy tham chiếu README| ≤ 0,15 m **và** |trung vị (đáy box − `ground_z`)| ≤ 0,15 m.
- **H2 · `L-SIZE`:** có lô mà kích thước bị nhân một hệ số chung, vì model hoặc khâu đổi đơn vị co giãn box. Bác bỏ nếu ở mọi lô, trung vị dài, rộng, cao của Car lệch ≤ 8% so với trung vị của các lô còn lại **và** tỉ lệ box nằm trong Bảng 4.3 ≥ 0,7.
- **H3 · `L-XY`:** có lô mà box lệch cùng một hướng trên mặt bằng, vì calib LiDAR hoặc phép đổi trục sai. Bác bỏ nếu ở mọi lô, độ dài vectơ trung vị (tâm box − tâm điểm LiDAR trong box) ≤ 0,2 m.
- **H4 · `L-YAW`:** có lô mà một class quay ngược đầu hàng loạt, vì nhầm quy ước yaw (0–2π, ngược kim đồng hồ từ +x). Bác bỏ nếu ở mọi lô, tỉ lệ box lệch > 135° so với Car gần nhất trong 8 m ≤ 0,25 và không lô nào cao hơn trung vị các lô khác quá 0,2.
- **H5 · lô sạch:** ít nhất một lô không có lỗi cả lô. Bác bỏ nếu cả 6 lô đều vượt ngưỡng ở ít nhất một chỉ số **và** đã mở box xác nhận.

## 2. Thống kê sẽ tính (script)

Tính theo từng class trong từng lô, chỉ box trong 50 m. "So với lô khác" = trung vị của 5 lô còn lại cùng class.

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box (z − h/2) | Car, Truck, Cyclist, Pedestrian | đáy tham chiếu README (Car −1,74 …) và lô khác | lệch > 0,15 m so với tham chiếu **và** > 0,1 m so với lô khác → `L-Z` |
| Trung vị (đáy box − `ctx.ground_z`) | như trên | 0 | \|giá trị\| > 0,15 m → củng cố `L-Z` |
| Trung vị dài, rộng, cao | Car, Truck, Pedestrian | trung vị lô khác, Car điển hình 4,42 × 1,80 × 1,55 | một cạnh lệch > 8% so với lô khác → `L-SIZE` |
| Tỉ lệ box trong Bảng 4.3 | mọi class đủ box | lô khác | < 0,7 và thấp hơn lô khác ≥ 0,2 → củng cố `L-SIZE` |
| Vectơ trung vị (tâm box − tâm điểm trong box), chỉ box ≥ 20 điểm | Car | 0 và lô khác | độ dài > 0,2 m, cùng hướng ở ≥ 60% box → `L-XY` |
| Tỉ lệ lệch yaw > 135° so với Car gần nhất 8 m | Cyclist, Car | lô khác | > 0,25 và cao hơn lô khác ≥ 0,2 → `L-YAW` |
| Tỉ lệ box bị cờ theo mã E1–E8 | mọi class | lô khác | gấp ≥ 2 lần trung vị lô khác → mở box xem |

Mỗi cảnh báo phải ghi trong `evidence`: giá trị, `n`, giá trị tham chiếu và trung vị các lô khác.

## 3. Ngân sách 40 lần mở box

T1 đo trên frame Day 24, không thuộc 6 lô, nên T1 dùng 0 lượt. Nếu lỡ mở box của 6 lô ở T1 thì ghi vào `audit_log.csv` và trừ vào cột dự phòng.

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 3 | 2 | 2 | 7 |
| lo2 | 0 | 3 | 2 | 2 | 7 |
| lo3 | 0 | 3 | 2 | 2 | 7 |
| lo4 | 0 | 3 | 2 | 2 | 7 |
| lo5 | 0 | 3 | 2 | 1 | 6 |
| lo6 | 0 | 3 | 2 | 1 | 6 |
| **Cộng** | **0** | **18** | **12** | **10** | **40** |

Cách rút box:

- **Vòng 2 (3 box mỗi lô):** lô có cảnh báo: 2 box có độ lệch lớn nhất theo chỉ số bị cảnh báo + 1 box ngẫu nhiên cùng class (seed `MANTIS-SHRIMP`). Lô không có cảnh báo: 3 box ngẫu nhiên trong class nhiều box nhất, ưu tiên box gần (< 30 m) để thấy rõ trong point cloud và camera.
- **Vòng 3 (2 box mỗi lô):** sau khi sửa, mở 2 box **khác** với box đã mở ở vòng 2, cùng class đã sửa. Lô không sửa: 2 box ngẫu nhiên khác để tránh bỏ sót.
- **Dự phòng (10):** chỉ dùng khi bằng chứng mâu thuẫn (script cảnh báo nhưng box mở ra trông đúng, hoặc ngược lại), hoặc khi cần xem camera lần 2 cho `L-YAW`. Lấy dự phòng phải báo P3 và ghi dòng "thay đổi" ở mục 5.
- P3 giữ sổ ngân sách. Không ai mở box mà chưa báo P3.

## 4. Khi nào dừng, khi nào kết luận

- **Script cảnh báo một lô:** mở tối đa 3 box (vòng 2), xem view bên (side view) để đo đáy box và mặt đường; với `L-YAW` xem ảnh camera ít nhất 2 box. Chỉ sửa cả lô khi ≥ 2/3 box mở ra lệch cùng chiều và cùng cỡ với `evidence`.
- **Kết luận là lỗi cả lô khi đủ cả 3:** (a) chỉ số vượt ngưỡng ở mục 2 trên một class đủ box; (b) lệch rõ hơn hẳn 5 lô còn lại (không phải lỗi chung của model); (c) ≥ 2/3 box mở ra xác nhận cùng kiểu lỗi.
- **Coi lô không có lỗi cả lô khi:** không chỉ số nào vượt ngưỡng, hoặc vượt nhưng 5 lô kia cũng lệch y như vậy (khi đó ghi vào báo cáo lỗi model, lô vẫn `L-NONE`). Vẫn mở ngẫu nhiên 3 box ở vòng 2 để tránh bỏ sót.
- **Mã lỗi từng box** dùng E1–E8 và mức `nang` / `chinh` / `nhe` theo README. Lỗi lẻ (E5 thiếu box, E6 box ma) chỉ ghi phiếu lỗi, không làm lô thành lỗi cả lô.
- **Sửa:** tham số sửa lấy từ số đo của script (ví dụ `dz` = −(trung vị đáy box − đáy tham chiếu)), không đoán. Sau khi sửa, chạy lại script: chỉ số phải về trong ngưỡng, 2 box vòng 3 phải đúng; nếu chỉ số xấu đi thì hoàn tác.
- **Quyết định (áp cho lô sau khi sửa):** sửa làm tệ hơn → hoàn tác rồi xét lại; bằng chứng chỉ dựa trên vài box hoặc lô có < 8 box QC → **Hold** (ghi `root_cause`, `qc_shortfall` nếu thiếu box); các lô khác của cùng model cũng lệch y như vậy → lỗi model, **Release**; `batch_report_sau_sua.json` vẫn cảnh báo trên class đủ box và lệch rõ hơn lô khác → **Rework** (ghi `root_cause`); còn lại, kể cả còn vài lỗi lẻ → **Release**.
- **Nguyên nhân gốc** chọn một trong `nhãn`, `model`, `cảm biến`, `quy trình`: lệch đều theo z/kích thước/yaw trên một lô → ưu tiên `quy trình` (khâu xuất hoặc đổi trục); lệch xy cùng hướng → `cảm biến` (calib); cùng lỗi trên mọi lô → `model`.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- thay đổi 03:10 (12/12): `L-XY` đo trên **Cyclist + Pedestrian** (box ≥ 20 điểm), không đo trên Car vì: LiDAR chỉ quét mặt gần của xe nên tâm điểm lệch 0,8–1,2 m ở **mọi** lô, che mất lệch 0,2–0,3 m. Ngưỡng giữ nguyên (> 0,2 m, cùng hướng ≥ 60 %).
- thay đổi 03:10 (12/12): `L-Z` cần **cả hai** điều kiện (lệch tham chiếu README > 0,25 m **và** |đáy − `ground_z`| > 0,3 m) vì luật mẫu chỉ so với tham chiếu đã cờ nhầm lo1, lo3, lo4 (Cyclist/Pedestrian đứng trên vỉa hè, so với mặt đất chỉ lệch +0,07…+0,21 m).
- thay đổi 03:10 (12/12): `L-SIZE` dùng tỉ lệ Car trong Bảng 4.3 < 0,3 (5 lô kia 0,51–0,69); `L-YAW` dùng tỉ lệ Cyclist ngược > 0,45 với ≥ 8 cặp (cao nhất hiện tại 0,41 ở lo3, n = 17, chưa tách khỏi giao thông hai chiều).
- thay đổi 17:05 (12/12): **luật quyết định với box ma (E6)**. `qc_sample.py summary` gợi ý Rework khi một mã lặp > 30 % mẫu, nhưng E6 (box đặt lên bụi cây, hàng rào, cột, tường) có ở **mọi** lô: tỉ lệ box < 20 điểm và khối điểm thấp < 60 % chiều cao box ngang nhau ở 6 lô, vòng soi box thấy E6 ở lo1, lo3, lo5, lo6, T1 Day 24 cũng vậy. Theo README ("các lô khác của cùng model cũng lệch y như vậy → lỗi model, lô vẫn Release"), nhóm dùng: lô có tỉ lệ E6 mức `chinh` trong QC **≥ 2 lần trung vị tỉ lệ đó của 5 lô còn lại** → **Rework**, `root_cause` = `model`; các lô khác → **Release**, ghi E6 là lỗi chung vào `model_defect_report.md` và phiếu lỗi. Mã lặp khác E6 vẫn theo ngưỡng 30 % của `qc_sample.py`. Mức E6: `chinh` khi LiDAR và ảnh cùng cho thấy không có vật; `nhe` khi box ở xa hoặc bị che, không chắc.
- thay đổi 18:20 (12/12): **đóng H4 · `L-YAW`** — P4 mở 3 box lo3, 0/3 xác nhận: 2 box là box ma trong hàng cây sau bụi rào (cam06/cam08 không thấy người hay xe đạp), 1 box bị đầu xe che kín. Tỉ lệ 0,41 là nhiễu từ box rác và xe đạp đỗ, không phải lỗi cả lô. Ngưỡng > 0,45 giữ nguyên; `L-YAW` vẫn chỉ là dấu hiệu, phải xem camera trước khi kết luận.
- thay đổi 18:20 (12/12): `batch_report*.json` thêm khoá `rules` (evidence của mọi luật, kể cả luật không cờ) để lô bị cờ không còn mất số của các luật khác; `evidence` giữ nguyên hình dạng cũ nên `flags.csv` và `scripts/make_present.py` không đổi. Đây là lỗi tôi tự soát ra khi cần trả lời câu hỏi `L-YAW` cho lo3 mà lo1/lo4/lo6 lại không có số.
