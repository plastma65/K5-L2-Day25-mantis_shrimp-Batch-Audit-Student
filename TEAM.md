# TEAM · Day 25

- Mã nhóm: MANTIS-SHRIMP (dùng đúng chuỗi này cho `--group`, seed QC và `diagnosis.json`)
- Lớp: L3
- Lead: Trần Tuấn Anh (P1) · máy chung giữ đủ 6 lô: máy P1

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân.

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 2A202603230 | Trần Tuấn Anh | P1 | Lead + hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc; giữ task lo1, lo2 |
| 2A202603344 | Nguyễn Đức Hạnh | P2 | Script: `batch_checks.py`, `fix_lot.py`, `script_note.md`; giữ task lo3 |
| 2A202603354 | Nguyễn Tiến Thịnh | P3 | Nhật ký: `audit_log.csv`, `fix_log.csv`, ngân sách, báo cáo lỗi model, phiếu lỗi; giữ task lo4 |
| 2A202603227 | Doãn Tùng Lâm | P4 | QC: rút mẫu ≥ 60 box, `qc.csv`, `decision.md`; giữ task lo5 |
| 2A202604046 | Hoàng Mạnh Hùng | P5 | Thành viên thứ 5: nhắc giờ, đổi vòng, soát tên tệp, slide `present.pdf`; giữ task lo6 |

## Chia vòng

**Nhóm 3 người**

| Vòng | P1 | P2 | P3 |
| --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5, lo6 |
| 2 · Mở box và sửa | lo5, lo6 | lo1, lo2 | lo3, lo4 |
| 3 · Xác minh sau sửa | lo3, lo4 | lo5, lo6 | lo1, lo2 |

**Nhóm 4 người**

| Vòng | P1 | P2 | P3 | P4 |
| --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3, lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3, lo4 |

**Nhóm 5 người**

| Vòng | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3 | lo4 |

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | P1 |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | P2 |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | P3 |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | P4 |
| Thành viên thứ 5: nhắc giờ, đổi vòng, tên tệp, slide | P5 |

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.
