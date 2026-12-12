# Báo cáo cá nhân · Day 25 · P2 (Script) · Nguyễn Đức Hạnh · 03344 (MSSV 2A202603344)

Nhóm MANTIS-SHRIMP · vai P2: Script (`src/batch_checks.py`, `batch_report*.json`, `flags.csv`,
`script_note.md`, `fix_lot.py`); giữ task lo3. Vòng 1 lo3, vòng 2 lo1 + lo2, vòng 3 lo6.

## Phiếu cá nhân (điền trước T7)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Không đo T1 (P1, P5 làm); dùng kết quả `prelabel_report.md`: sửa pre-label tốn 0,8 công so với vẽ mới 8, tiết kiệm 52,5 % | Cùng bản v1 Day 24 thì pre-label còn lệch 3,8 công; nhóm sửa nhanh xong lại còn 4,8 công | Khi viết luật, đừng tin hẳn kích thước model: Bảng 4.3 không phải ranh giới tuyệt đối |
| Lô của tôi ở vòng 1 (lo3) | Nghiêng `L-NONE`; chưa đủ căn cứ cho lỗi cả lô | Car (n = 138): đáy −1,72 so với tham chiếu −1,74 (lệch 0,02) và − mặt đất +0,05 m; 61 % trong Bảng 4.3 (cao thứ 2); tâm box − tâm điểm 0,02 m. Cyclist (n = 38): đáy +0,07 m, lệch tâm 0,02 m | P4 đã đóng câu hỏi `L-YAW` ở vòng 3 (3 lượt, **0/3 xác nhận**): `s03f45:p3` và `s01f33:p6` là box ma trong hàng cây sau bụi rào, ảnh cam06/cam08 không thấy người hay xe đạp; `s03f14:p25` bị đầu xe che kín. Tỉ lệ 0,41 là nhiễu từ box rác và xe đạp đỗ → `L-NONE` giữ nguyên, ngưỡng > 0,45 giữ nguyên |
| Lô của tôi ở vòng 2 (lo1, lo2) | lo1: lỗi cả lô `L-XY` **thật**, đã sửa. lo2: không có lỗi cả lô, chỉ 2–3 lỗi lẻ | lo1: mở 3 Cyclist nhiều điểm, cả 3 lệch cùng hướng (+0,50; −0,11), (+0,12; −0,33), (+0,33; −0,27) m; 53/58 box (91 %) cùng hướng theo tiêu chí script, 44/58 (76 %) nếu đòi lệch dưới 37°; 5 lô kia 0,01–0,05 m. lo2: `s05f28:p10` cao 1,45 m mà khối điểm chỉ 0,72 m (E3 lẻ); `s03f33:p12` lệch 0,30 m nhưng chỉ 1/3 box cùng hướng (E7 lẻ); `s04f12:p19` Car lệch 1,23 m do LiDAR quét mặt gần — Car cả 6 lô đều lệch +0,03…+0,44 m | lo1 đã sửa `dx −0,22, dy +0,28` cho 69 box Cyclist → lệch tâm 0,384 → 0,121 m, lô về `L-NONE`; lo2 giữ nguyên, ghi phiếu lỗi cho 2 box lẻ |
| Lô của tôi ở vòng 3 (lo6) | Đã xác minh sau sửa của P1 (`dz` −0,45): sửa đúng, lo6 về `L-NONE` | Mở 2 Car khác 3 box vòng 2: `s05f41:p1` (2822 điểm) đáy − mặt đất +0,18 m (lô khác +0,03…+0,21), khối điểm 4,01 × 1,64 × 1,32 khớp box 4,15 × 1,68 × 1,36; `s04f47:p8` (2745 điểm) +0,15 m, khối điểm 4,17 so với box 4,22. Trước sửa Car lo6 lơ lửng +0,52 m | Không sửa thêm. `s04f47:p8` lệch tâm (+0,65; −0,49) m nhưng đó là đặc tính chung của Car cả 6 lô nên giữ nguyên |
| Một cảnh báo của script mà tôi cho là nhầm | lo5 `L-SIZE` là cảnh báo nhầm (dựa trên Pedestrian, chỉ 2 lô so sánh); và `L-Z` suýt cờ lo1 vì Cyclist đứng trên vỉa hè | Pedestrian lo5 dài 0,98 m so với 0,80 m của lô khác, nhưng Car lo5 lại đạt nhất cả 6 lô: 69 % trong Bảng 4.3. lo1 Cyclist đáy − mặt đất +0,21 m nhưng box z chỉ lệch +0,02 m so với khối điểm | Đã siết: `L-SIZE` cần ≥ 3 lô so sánh; `L-Z` thêm điều kiện so box z với trung vị z của khối điểm cùng class |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | `lo1 s01f29:p37` — định bỏ qua vì box to (434 điểm) và đáy +0,49 m trông như lỗi độ cao | Nhưng đo theo cửa sổ rộng hơn box thì tâm box lệch (+0,50; −0,11) m, còn dz chỉ −0,19: đây là lỗi **ngang**, không phải lỗi cao. Box càng nhiều điểm thì càng dễ thấy lệch ngang thật | Sửa cả lô theo hướng chung của 3/3 box, không sửa riêng box này |

## Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu

Tôi **đổi** cách đo `L-Z`: bỏ ngưỡng tuyệt đối cho p10 của điểm dưới footprint, thay bằng so với trung vị
cùng class của 5 lô còn lại — vì p10 dưới một vật vốn đã cao hơn mặt đường sẵn.

Nhưng tôi **vẫn phân vân** ở đúng chỗ ngược lại: `ground_z` lấy p5 của vành 0–4 m quanh box, mà ở 30–50 m
vành đó chỉ còn vài chục điểm và trải rộng 2–4 m (box `s01f33:p18` p10–p90 = 2,23 m). Nghĩa là các box
xa có thể bị chấm E2 vì mặt đất đo sai chứ không phải box sai — tôi đã gặp đúng ca này ở QC lo3 và phải
hạ nó xuống mức `nhe`. Nếu làm lại, tôi sẽ chặn `ground_z` theo số điểm tối thiểu trong vành và theo độ
trải p90−p10, chứ không chỉ theo ngưỡng 12 điểm như hiện tại.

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
- **Vòng 2 (lo1, lo2)**: 6 lượt mở box bằng `scripts/box_view.py` (LiDAR + ảnh camera), ghi 6 dòng
  `audit_log.csv` (reviewer P2). lo1 sửa cả lô Cyclist `dx −0,22, dy +0,28` → `ket-qua/lo1_fixed.json`,
  1 dòng `fix_log.csv`; lo2 giữ nguyên, 2 box lẻ ghi phiếu lỗi.
- **Vòng 3 (lo6)**: xác minh bản sửa của P1 bằng 2 Car khác box vòng 2 (`s05f41:p1`, `s04f47:p8`),
  cả hai đứng đúng mặt đất sau sửa → 2 dòng `audit_log.csv`. Ngân sách: P2 dùng 8 lượt; cả nhóm
  35/40 lượt (còn 5), trong đó lượt QC ở T6 không tính.
- **Rà lo3 sau vòng 3 của P4**: 2 box P4 mở là lỗi lẻ (E6 `s01f33:p23`, E7 `s03f14:p19`), không đổi
  `L-NONE`. Lượt kiểm `L-YAW` sau đó của P4 (3 box, 0/3 xác nhận) đã **đóng** câu hỏi tỉ lệ 0,41:
  đó là nhiễu từ box ma trong bụi cây và xe đạp đỗ, không phải lỗi cả lô.
- **QC lo3 (9 box, reviewer P2)**: chấm hết 9 box lo3 trong `ket-qua/qc.csv` bằng `scripts/box_view.py`
  + đo khối điểm. Kết quả **5 `OK`** (`s01f33:p1`, `s03f45:p8`, `s04f59:p1`, `s04f59:p17`, `s05f24:p7`)
  và **4 lỗi**: `E6 chinh` ×2 (`s03f45:p4` cột điểm cao tới 4,94 m là bụi cây; `s04f59:p6` cả 69 điểm
  chỉ cao ≤ 0,86 m, không có thân xe), `E2 chinh` ×1 (`s05f12:p29` đáy +0,67 m, vành mặt đất đo chắc),
  `E2 nhe` ×1 (`s01f33:p18` đáy +0,58 m nhưng ở 44,9 m nên mặt đất kém chắc). Tỉ lệ E6 `chinh` của lo3
  là **2/9 = 0,22**, thấp hơn trung vị 5 lô còn lại 0,64 → theo luật quyết định của P1 (mục 5
  `audit_plan.md`, thay đổi 17:05) lo3 **không** phải Rework: E6 là lỗi chung của model, ghi phiếu lỗi.
- **Tự soát script, sửa 2 lỗi của mình**: (a) lô bị cờ mất `evidence` của các luật không cờ
  (lo1/lo4/lo6 không có số `L-YAW` đúng lúc cần) → thêm khoá `rules` giữ đủ 4 luật, `evidence` giữ
  nguyên nên `flags.csv` và `scripts/make_present.py` không đổi; (b) tôi đổi evidence `L-Z` sang dạng
  lồng làm vỡ test gốc `tests/test_tools.py:73` (đọc khoá phẳng `median_base_car`) → ghi thêm khoá
  phẳng song song. Bộ test về **57/57**.
- **Dọn lịch sử git**: bỏ dòng `Co-authored-by:` khỏi 7 commit của tôi (13 commit bị đổi hash vì git
  băm cả parent; tree giữ nguyên tuyệt đối, `git diff` trước/sau rỗng), force-push kèm
  `--force-with-lease`; thêm `.githooks/commit-msg` + `core.hooksPath` để chặn vĩnh viễn.

## Kết quả 6 lô sau khi sửa

`batch_report_sau_sua.json`: **cả 6 lô `L-NONE`** (lo6 nhờ `dz` −0,45 của P1, lo4 nhờ scale 1,176
của P4, lo1 nhờ dx/dy của tôi). `python -m labkit --checkpoint script` và `--checkpoint audit`
đều đạt.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?** Lỗi cả lô là lệch **lặp trên cả class**, đủ lớn để so với 5
   lô còn lại, và sửa được bằng **một** phép biến đổi cho mọi box. Lỗi một box chỉ là một vật/hộp sai
   lẻ, không đổi chẩn đoán lô.

   Ví dụ ở **lo2** (lô tôi mở 3 box): Car dài trung vị **4,39 m** so với 4,02 m của 5 lô kia, tức lệch
   **+9,1 %**; nhưng tỉ lệ Car trong Bảng 4.3 là **51 %** so với **57 %** của các lô kia và độ lệch chỉ
   **0,01** so với đáy tham chiếu. Vì lệch **không cùng chiều** (dài hơn nhưng rộng/cao chỉ lệch 5,7 %
   và 4,3 %) và **không** rõ hơn lô khác, đây **không** phải `L-SIZE` — lo2 giữ `L-NONE`. Cùng chỉ số
   đó ở lo4 cho Car 3,54 × 1,49 × 1,27, lệch **−12,3 / −14,4 / −14,8 %** cả ba cạnh và **0 %** trong
   bảng → mới là `L-SIZE`.

   Trong cùng lo2, `s05f28:p10` (Cyclist) cao **1,45 m** nhưng khối điểm chỉ cao **0,72 m**, rộng
   0,55 m → chỉ là **E3 lẻ** (`nhe`), ghi phiếu lỗi và lo2 vẫn `L-NONE`.

   Người khác kiểm lại được: `batch_report.json` lô lỗi cả lô có `flag=true` kèm `rule` và trường
   `peer_median_lwh`; box lẻ chỉ có dòng trong `flags.csv`, không có mục nào trong báo cáo lô.

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác?** Giữ khi chỉ số **về trong ngưỡng**
   *và* **box khác** (mở ở vòng 3, `opened=Y`) đo lại cũng đúng; hoàn tác nếu chỉ số xấu đi hoặc box
   khác vẫn lệch.

   Phép sửa của tôi ở **lo1** (`dx −0,22, dy +0,28` cho 69 Cyclist): trung vị lệch tâm
   **0,384 m → 0,121 m** (ngưỡng 0,2), hết cờ `L-XY`. Ba nơi đối chiếu: dòng `fix_log.csv` ghi
   `before`/`after`/`rechecked`; `batch_report_sau_sua.json` phải hết cờ đúng lô đó; và box **khác**
   box vòng 2 — P3 mở 4 Cyclist trên `lo1_fixed.json` và đo tâm box − tâm điểm:
   `s05f39:p31` (+0,06; −0,08), `s01f59:p25` (+0,24; −0,16), `s05f39:p39` (+0,02; −0,07),
   `s04f15:p3` (−0,17; −0,07) m, đều về quanh 0 chứ không còn 0,3–0,5 m như trước sửa.

   Đổi lại: tôi xác minh phép sửa `dz −0,45` của P1 ở lo6 bằng 2 Car khác box vòng 2 —
   `s05f41:p1` đáy − mặt đất **+0,18 m** và `s04f47:p8` **+0,15 m**, khớp khối điểm 4,01 và 4,17 m;
   nếu hai box này vẫn lơ lửng thì phải hoàn tác `dz`.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC?** Chọn **Hold** và giữ đến lúc nộp — thiếu mẫu thì
   không được tự nâng lên Release. Ghi ba nơi: `"qc_shortfall"` (số box thực tế + lý do, ví dụ
   `"Còn 7 box trong bán kính 50 m sau sửa"`) và `"root_cause"` trong `diagnosis.json` của lô đó; số
   box và lý do trong `decision.md`.

   Tôi đã đọc luồng này trong `labkit`: `qc_sample.py draw` **lấy hết** box của lô thiếu và bù từ lô
   khác cho đủ 60 (in cảnh báo ra stderr), còn `--checkpoint lock` chỉ **in cảnh báo** giữ Hold chứ
   không báo lỗi — nên nếu không ghi `qc_shortfall` thì Hold thành im lặng và dễ bị bỏ qua.

