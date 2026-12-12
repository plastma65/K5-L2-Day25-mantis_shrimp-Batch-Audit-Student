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
| `batch_rule_base` | trung vị đáy box (z − h/2) theo class | lệch đáy tham chiếu README > 0,25 m **và** \|đáy − `ground_z`\| > 0,30 m **và** \|đáy − p10 điểm trong footprint\| lệch lô khác > 0,30 m | `L-Z` |
| `batch_rule_size` | trung vị dài/rộng/cao, tỉ lệ box trong Bảng 4.3 | một cạnh lệch > 8 % so với lô khác **và** tỉ lệ trong bảng < 0,3 hoặc thấp hơn lô khác ≥ 0,2, cần ≥ 3 lô so sánh | `L-SIZE` |
| `batch_rule_xy` | trung vị (tâm box − tâm điểm trong box), Cyclist + Pedestrian, box ≥ 20 điểm | độ dài > 0,2 m, cùng hướng ≥ 60 % box **và** > 1,25 × lô khác | `L-XY` |
| `batch_rule_yaw` | tỉ lệ Cyclist lệch yaw > 135° so với Car gần nhất trong 8 m | > 0,45 với ≥ 8 cặp **và** cao hơn lô khác ≥ 0,2 | `L-YAW` |

Điều kiện thứ ba của `L-Z` quan trọng vì hai lý do. Thứ nhất, mặt đất lấy trong vành 0–4 m quanh box,
nên box đứng trên **vỉa hè** trông như bị nâng: lo1 Cyclist có đáy − mặt đất +0,21 m (nghi oan) nhưng
box bám đúng khối điểm. Thứ hai, phép đo này **không lọc theo z** — lấy p10 của điểm nằm trong
footprint — nên box bị nâng không thể che mất mặt đường bên dưới nó; nếu lọc theo z thì đúng cái lỗi
cần bắt lại tự che mình, và độ lệch đo được chỉ còn một nửa (xem mục 5).

Đại lượng này là số tuyệt đối nên phải **so với lô khác**, không so với 0: p10 của điểm dưới một vật
đã cao hơn mặt đường sẵn. Trên dữ liệu thật, lô sạch lệch −0,13…+0,26 m so với lô khác, còn lo6
trước sửa lệch +0,58 m.

`L-YAW` chỉ là **dấu hiệu**: giao thông hai chiều, xe đạp đỗ ven đường và box ma trong bụi cây cũng cho
tỉ lệ cao, nên phải xem ảnh camera ít nhất 2 box trước khi kết luận (mục 4 của kế hoạch). Lượt kiểm lo3
của P4 là ví dụ đúng: 0,41 cao nhất 6 lô nhưng 0/3 box xác nhận.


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
- **`L-YAW` không cờ lo3 dù tỉ lệ ngược 0,41** (cao nhất 6 lô; 5 lô kia 0,13–0,37, trung vị 0,23):
  ngưỡng nghi ngờ > 0,45 nên chưa báo. **P4 đã kiểm và đóng câu hỏi ở vòng 3** (3 lượt mở, 0/3 xác
  nhận): `s03f45:p3` và `s01f33:p6` là box trong hàng cây sau bụi rào, ảnh cam06/cam08 không thấy người
  hay xe đạp — box ma, hướng không có nghĩa; `s03f14:p25` bị đầu xe che kín nên không đọc được hướng.
  Vậy 0,41 là **nhiễu từ box rác và xe đạp đỗ**, không phải lỗi cả lô. Ngưỡng > 0,45 giữ nguyên.

  Đo lại để củng cố: bỏ box < 20 điểm (mức chặn `L-XY` đang dùng) thì lo3 **không đổi** (0,412 →
  0,412, không box nào bị bỏ), còn lo1 giảm 0,257 → 0,214 và lo6 0,370 → 0,333. Box thưa điểm chỉ làm
  nhiễu lo1/lo6; lo3 cao vì lý do khác, đúng như lượt mở box thấy (vật đỗ, box ma). Vì vậy **không**
  siết thêm bằng số điểm mà dựa vào lượt mở box.

- **`L-XY` cờ lo1** với bằng chứng mạnh nhất trong các cảnh báo: Cyclist tâm box − tâm điểm
  (+0,21; −0,23) m, dài 0,31 m (n = 58), còn 5 lô kia chỉ 0,01–0,05 m. Hai cách đếm cùng hướng, ghi rõ
  để không lẫn: script dùng cos > 0 → **91 %** (53/58); nếu đòi chặt hơn, lệch dưới ~37° (cos > 0,8)
  thì còn **76 %** (44/58). Cả hai đều cao hơn hẳn 5 lô kia. Đã xác nhận bằng cách mở 3 box (xem mục 4)
  và sửa cả lô.
- **`L-Z` suýt cờ lo1 (cảnh báo nhầm tiềm ẩn):** Cyclist lo1 có đáy − mặt đất +0,21 m và lệch
  tham chiếu 0,38 m, đủ hai điều kiện cũ. Nhưng box z chỉ lệch +0,02 m so với trung vị z của khối
  điểm, và 3 box mở ra đều bám đúng độ cao (dz −0,19 / +0,03 / −0,14). Nguyên nhân là Cyclist
  đứng trên vỉa hè. Đã thêm điều kiện thứ ba để `L-Z` không cờ lo1.

## 3. Thứ script không bắt được và cách nhóm bù bằng cách mở box

- **E5 thiếu box** và **E6 box ma**: không quy tắc nào chứng minh được một vật có thật mà không
  có box, hay một box không có vật. `rule_points` chỉ cờ box quá ít điểm, mà vật ở xa hoặc bị
  che cũng ít điểm. Bù bằng cách mở box xem point cloud và ảnh camera.
- **E4 sai class** và **E8 occluded sai**: script không đọc được nhãn đúng, chỉ đọc được hình học.
- **E1 ngược hướng từng box lẻ**: `L-YAW` chỉ đo Cyclist so với Car gần nhất; Car ngược chiều
  trong dòng xe cùng chiều vẫn lọt.
- Lỗi cả lô chỉ trên class ít box (< 8) không bao giờ được cảnh báo, đúng như kế hoạch: ghi phiếu
  lỗi thay vì kết luận.

## 4. Kết quả mở box vòng 2 (6 lượt, P2)

Dùng `scripts/box_view.py` (LiDAR + ảnh camera) trên `data/`, ghi `ket-qua/audit_log.csv`.

**lo1 — 3 Cyclist nhiều điểm (> 200):** cả 3 box lệch cùng một hướng, đo bằng cửa sổ rộng hơn box
để không tự thiên lệch:

| Box | Điểm | Lệch tâm (m) | dz (box − điểm) |
| --- | ---: | --- | --- |
| `s01f29:p37` | 434 | (+0,50; −0,11), dài 0,51 | −0,19 |
| `s03f49:p21` | 249 | (+0,12; −0,33), dài 0,35 | +0,03 |
| `s05f39:p23` | 212 | (+0,33; −0,27), dài 0,42 | −0,14 |

3/3 cùng hướng nên đủ điều kiện sửa cả lô: `--dx -0.22 --dy 0.28` cho 69 box Cyclist. Sau sửa
Cyclist lệch tâm 0,121 m (ngưỡng 0,2), lo1 về `L-NONE`. Kiểm thêm: lệch cùng hướng ở cả 4 góc
phương vị nên là phép dịch thật, không phải hiệu ứng che khuất; 53/58 box (91 %) cùng hướng theo tiêu
chí của script, 44/58 (76 %) nếu đòi lệch dưới 37°; lo4 và lo5 chỉ 16–17 % nên không sửa hai lô đó.

**lo2 — 2 Cyclist cao < 1,5 m + 1 Car dài > 4,6 m:** không có lỗi cả lô.

- `s05f28:p10` Cyclist: lệch tâm (−0,05; −0,06) m bình thường, nhưng cao 1,45 m trong khi khối
  điểm chỉ cao 0,72 m và rộng 0,55 m → E3 lẻ (mức `nhe`).
- `s03f33:p12` Cyclist: lệch (−0,19; −0,23) m nhưng chỉ 1/3 box lo2 lệch hướng này → E7 lẻ.
- `s04f12:p19` Car: kích thước khớp khối điểm (4,91 × 2,37 × 2,00 so với 4,45 × 2,24 × 1,99);
  lệch tâm (+0,68; +0,74) m là do LiDAR chỉ quét mặt gần của xe dài, và Car ở cả 6 lô đều lệch
  +0,03…+0,44 m → đặc tính chung của model, không phải lỗi lô.

Ngân sách: 6 lượt của P2 (3 lo1 + 3 lo2) + 2 lượt vòng 3 lo6 = **8 lượt P2**. Cả nhóm đến 18:20 ngày
12/12: **35/40 lượt**, còn 5. Lượt QC ở T6 không tính vào ngân sách (RULES.md), nên 9 box lo3 tôi chấm
không tiêu lượt.

## 5. Bài học từ harness dữ liệu giả

`local/make_fake_data.py` gieo lỗi vào **box** chứ không vào vật (điểm LiDAR là vật sạch). Lần đầu
tôi gieo cả điểm lẫn box nên lo6 giả không bị bắt — harness không tái hiện được lỗi `L-Z` thật. Sửa
harness thì lo6 giả bị bắt đúng.

Chính lần đó lộ ra lỗi trong luật của tôi: điều kiện thứ ba ban đầu lọc điểm theo `|z − box.z| ≤ h/2`,
tức box bị nâng chỉ nhìn thấy nửa trên của khối điểm, nên độ lệch đo được bị giảm đúng một nửa —
0,55 m gieo vào chỉ còn 0,248 m, dưới ngưỡng 0,30. Đã đổi sang p10 của điểm trong footprint **không
lọc z**: cùng dữ liệu giả cho +0,58 m, vượt ngưỡng rõ ràng.

Nhưng bản sửa đầu tiên vẫn sai ở chỗ khác, và chỉ dữ liệu **thật** mới lộ ra: tôi so p10 đó với ngưỡng
tuyệt đối 0,30 m, trong khi p10 của điểm dưới một vật đã cao hơn mặt đường sẵn. Kết quả là lo6 thật
trước sửa chỉ lệch +0,18 m và **không còn bị bắt** — luật mất đúng ca nó phải bắt. Đã đổi sang so với
trung vị của 5 lô còn lại: lo6 lệch +0,58 m, lô sạch chỉ −0,13…+0,26 m. Đây là lý do phải thử cả hai
chiều: harness giả một mình không đủ.

Lưu ý: lo7 (gieo lỗi yaw) vẫn không bị bắt, nhưng đó là hạn chế của harness — nó gieo yaw ngẫu nhiên
0 hoặc π nên đảo yaw chỉ xáo lại nhãn, không tạo được lỗi "cả lô quay ngược". Luật `L-YAW` không đổi.

## 6. Hai lỗi trong chính script, tự soát sau khi P4 đóng `L-YAW`

Sửa lúc 16:10–18:20 (12/12).

**Lỗi 1 — lô bị cờ làm mất số của các luật không cờ.** `run()` chỉ ghi `evidence` của luật đã cờ, nên
lo1 (`L-XY`), lo4 (`L-SIZE`), lo6 (`L-Z`) **không có** số `L-YAW` trong báo cáo. Đúng lúc cần trả lời
"lo3 0,41 so với các lô khác thế nào" thì chính các lô đó lại mất số. Đã thêm khoá `rules` giữ evidence
của **mọi** luật cho mọi lô; `evidence` giữ nguyên hình dạng cũ nên `flags.csv` và
`scripts/make_present.py` không phải đổi. Kết luận 6 lô không đổi.

**Lỗi 2 — đổi tên khoá làm vỡ test có sẵn của repo.** Tôi đổi evidence `L-Z` sang dạng lồng theo class
(`evidence["car"]["median_base"]`), trong khi test gốc `tests/test_tools.py:73` đọc khoá phẳng
`median_base_car` của bản starter. Test đỏ, và đây là **lỗi của tôi** chứ không phải test sai — test đó
do repo cấp. Đã ghi thêm ba khoá phẳng (`median_base_<cls>`, `n_<cls>`, `ref_<cls>`) song song với dict
theo class, nên cả hai cách đọc đều đúng.

Hai lỗi này không đổi phán quyết nào (`batch_report.json` vẫn lo1 `L-XY`, lo4 `L-SIZE`, lo6 `L-Z`;
`batch_report_sau_sua.json` sạch cả 6 lô), nhưng chúng chỉ lộ ra khi có người hỏi đúng câu — đáng ghi
lại hơn là im lặng sửa.

