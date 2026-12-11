# Kế hoạch nhóm MANTIS-SHRIMP · Day 25 Tìm lỗi cả lô trong pre-label

- Lớp: L3 · Fork: https://github.com/plastma65/K5-L2-Day25-mantis_shrimp-Batch-Audit-Student
- Lead: P1 (`plastma65`) · Mã nhóm dùng thống nhất: **`MANTIS-SHRIMP`** (`--group`, seed QC, `diagnosis.json`)
- Mục tiêu: chẩn đoán đúng mã `L-*` cho cả 6 lô, **không báo nhầm** lô sạch (bị trừ điểm), dùng ≤ 40 lượt soi, sửa xong lô nào thì **Release** lô đó, có ≥ 60 box QC.
- Chia vai: **ngẫu nhiên** bằng `random.Random("mantis_shrimp-d25").shuffle(...)` trên danh sách 5 người, gán lần lượt P1…P5 theo thứ tự vai trong `TEAM.md`. Ai chạy lại cũng ra đúng kết quả này.

## 1. Phân công

| Mã | GitHub | Giữ task CVAT | Vai chung cả buổi | File làm chủ |
| --- | --- | --- | --- | --- |
| P1 | `plastma65` | lo1, lo2 + **máy chung** (đủ 6 lô) | **Lead + hướng dẫn**: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc; gộp file, push, đặt tag | `TEAM.md`, `plan.md`, `ket-qua/audit_plan.md`, `ket-qua/diagnosis.json`, `report/team/group_report.md` |
| P2 | `duchanhdev` | lo3 | **Script**: viết `batch_rule_*`, chạy báo cáo trước/sau sửa, `fix_lot.py` | `src/batch_checks.py`, `ket-qua/batch_report*.json`, `ket-qua/flags.csv`, `ket-qua/script_note.md` |
| P3 | `thinhnguyen83205` | lo4 | **Nhật ký**: nhật ký mở box và sửa, đếm ngân sách, báo cáo lỗi model, phiếu lỗi | `ket-qua/audit_log.csv`, `ket-qua/fix_log.csv`, `ket-qua/model_defect_report.md`, `ket-qua/tickets/TK-*.md` |
| P4 | `doantunglam` | lo5 | **QC**: rút mẫu, chia box, tổng hợp, ghi quyết định | `ket-qua/qc.csv`, `ket-qua/decision.md` |
| P5 | `hung096849` | lo6 | **Thành viên 5**: nhắc giờ, đổi vòng, soát tên tệp, slide | `ket-qua/present.pdf`, `ket-qua/prelabel_report.md` (T1, cùng P1) |

Mỗi người viết báo cáo cá nhân `report/team/<MSSV>_<HoTen>.md` (phiếu cá nhân + 3 câu exit ticket).

### Chia vòng T4 (bảng nhóm 5 người trong `TEAM.md`)

| Vòng | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3 | lo4 |

Máy giữ task **không đổi**: đổi vòng thì **người** sang ngồi máy giữ task của lô đó (lo1, lo2 ở máy P1; lo3 máy P2; lo4 máy P3; lo5 máy P4; lo6 máy P5). Không tạo lại task.

## 2. Mỗi người luôn làm

1. Trước giờ lab: clone fork, tạo venv, `pip install -r requirements.txt`, `python check_setup.py`, tải `d25-lots.enc` (164 MB) vào thư mục repo. **Không commit `*.enc`, `data/`, `local/`.**
2. Khi Coach đọc mật khẩu: mở gói vào `data/`, tạo task CVAT **chỉ cho lô mình giữ** (`--group MANTIS-SHRIMP --lot <n>`).
3. Mỗi lần mở box trong CVAT: ghi ngay một dòng vào `local/audit_<Px>.csv` (cột `reviewer` = mã vai, `opened=Y`), gửi P3 gộp. **Hỏi P3 còn bao nhiêu lượt trước khi mở.**
4. Khi mô tả lỗi: ghi mã vai, không ghi tên thật. Kết luận nào cũng có số.
5. Điền phiếu cá nhân trong lúc làm (trước T7), viết báo cáo cá nhân sau T8.

## 3. Ai sửa file nào (tránh xung đột git)

| File / thư mục | Chủ | Người khác |
| --- | --- | --- |
| `TEAM.md`, `plan.md`, `audit_plan.md`, `diagnosis.json`, `group_report.md` | P1 | gửi đề xuất cho P1 |
| `src/batch_checks.py`, `batch_report*.json`, `flags.csv`, `script_note.md` | P2 | góp luật/ngưỡng qua P2 |
| `audit_log.csv`, `fix_log.csv`, `model_defect_report.md`, `tickets/` | P3 | ghi dòng của mình ở `local/`, gửi P3 gộp |
| `lo<n>_fixed.json` | người giữ lô ở **vòng 2** | gửi về máy chung (P1) |
| `qc.csv`, `decision.md` | P4 | mỗi người điền dòng QC thuộc lô mình giữ task, gửi P4 |
| `present.pdf`, `prelabel_report.md` | P5 (T1 cùng P1) | gửi số liệu |
| `report/team/<MSSV>_<HoTen>.md` | từng người | không sửa của người khác |

Cách đẩy: mỗi người commit **chỉ file mình làm chủ** rồi `git pull --rebase` trước khi `git push`. Hai mốc tag `lock-d25` và `submit-d25` **chỉ P1 đặt**, mỗi tag một lần.

## 4. Lịch theo giờ (cập nhật 12/12 03:20: hạn nộp **23:59 ngày 12/12**)

Coach chốt hạn là **12 giờ đêm 12/12** (không phải 12:00 trưa). Lịch giãn lại cho mọi người ngủ đủ; ai trễ mốc thì báo P1 để dồn việc.

| Mốc (12/12) | Chặng | P1 (Lead) | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- | --- |
| ✅ 11/12 15:00 | T1–T2 | `TEAM.md`, `plan.md`, `audit_plan.md`, `prelabel_report.md`; task lo1, lo2 | Tạo task lo3 | Tạo task lo4 | Tạo task lo5 | Tạo task lo6 |
| ✅ 03:10 | Đêm 11→12/12 | T1 đo lại với Day 24 v1; vòng 1 lo1 + lo2; **vòng 2 lo6** (`lo6_fixed.json`, 3 lượt mở); nháp `diagnosis.json`, `group_report.md`, báo cáo cá nhân | | | | |
| **10:00** | T3 script | | **Push** `batch_checks.py` (luật theo mục 5 `audit_plan.md`), `batch_report.json`, `flags.csv`, `script_note.md` | Rà `audit_log.csv`, `fix_log.csv` đã có | Đọc `qc_sample.py` | Theo dõi mốc |
| 10:00–11:30 | T4 vòng 1 · đọc báo cáo | ✅ lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 11:30–14:00 | T4 vòng 2 · mở box, sửa, `lo<n>_fixed.json` | ✅ lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 14:00–16:00 | T4 vòng 3 · xác minh | lo5 + gom `_fixed.json`, `batch_report_sau_sua.json` | lo6 | lo1, lo2 + **gộp nhật ký**, `audit_report.py` | lo3 | lo4 |
| 16:00–18:00 | T5 báo cáo lỗi model | Nguyên nhân gốc từng lô | Số liệu class × khoảng cách | **`model_defect_report.md` + ≥ 3 phiếu** | Rút mẫu QC (`qc_sample.py draw`) | Khung slide |
| 18:00–20:00 | T6 QC + khóa | Chốt `diagnosis.json`, `labkit --checkpoint lock`, **tag `lock-d25`** | QC box lô đang giữ | QC box lô đang giữ | **Tổng hợp `qc.csv`, `decision.md`** | QC box lô đang giữ |
| 20:00–22:00 | T7–T8 slide, báo cáo | `group_report.md`, `verdict_revised.json` nếu đổi | Báo cáo cá nhân | Báo cáo cá nhân | Báo cáo cá nhân | **`present.pdf` 5 slide** + báo cáo cá nhân |
| **22:30** | Nộp nhóm | `labkit --checkpoint submit`, **tag `submit-d25`** | | | | |
| **trước 23:59** | Nộp LMS | Mỗi người tự nộp URL fork | ✓ | ✓ | ✓ | ✓ |

Phụ thuộc Day 24: ✅ Day 24 đã xong, v1 = `r2_L2_K2.csv` (không đổi); T1 đã đo lại với v1.

## 5. Cần có trước giờ lab

| Thứ cần | Ai | Ghi chú |
| --- | --- | --- |
| CVAT local `http://localhost:8080` chạy được | tất cả | không chạy được Docker thì ngồi cặp với máy giữ lô |
| `d25-lots.enc` đủ 163 952 712 byte | tất cả | `curl.exe -fL -o d25-lots.enc …` (lệnh trong README) |
| Repo Day 14 + venv PointPillars, 1 frame Day 24 và `local/day24_v1.csv` | P1, P5 | cho T1; thiếu thì xin Coach frame có sẵn |
| `checks.py` Day 24 | P1, P5 | dùng ở bước 5 của T1 |

## 6. Rủi ro

| Mức | Rủi ro | Cách xử lý |
| --- | --- | --- |
| Cao | Báo nhầm lỗi cả lô ở lô sạch → 0 điểm chẩn đoán lô đó và −1 | Chỉ kết luận khi đạt đủ điều kiện ở mục 4 của `audit_plan.md` (số + so lô khác + mở box xác nhận) |
| Cao | T3 (script) trễ: đến 01:40 ngày 12/12 P2 chưa push | P1 đã đọc trước lo1, lo2 bằng bản gốc và ghi ngưỡng luật ở mục 5 `audit_plan.md`; P1 có bản nháp luật ở máy. Đến **10:00** P2 vẫn chưa push thì P1 dùng bản nháp và push |
| Cao | Vượt 40 lượt soi | P3 giữ sổ, ai mở box phải báo P3 trước |
| Cao | `labkit` chỉ nhận MSSV toàn chữ số (`[0-9]+`) trong `TEAM.md` và tên báo cáo cá nhân, MSSV nhóm có chữ `A` | ✅ Theo Coach: dùng **5 số cuối** MSSV (đã đổi `TEAM.md`). Báo cáo cá nhân đặt tên `<5 số cuối>_<HoTen>.md`: 03230, 03344, 03354, 03227, 04046; **không sửa `labkit`** |
| Trung bình | Lộ dữ liệu VF / mật khẩu lên fork public | `.gitignore` đã chặn `data/`, `local/`, `*.enc`; P1 soát `git diff --cached --name-only` trước mỗi push |
| Trung bình | Sửa làm lô tệ hơn | Bản thử để ở `local/`, chỉ thay `ket-qua/lo<n>_fixed.json` khi chỉ số tốt lên |
