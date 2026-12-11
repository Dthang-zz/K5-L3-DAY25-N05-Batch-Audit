# Báo cáo nhóm · Day 25

- **Mã nhóm và level:** N05 · L3 (làm cá nhân, một thành viên P1 giữ cả 5 vai)
- **Phân công:** [TEAM.md](../../TEAM.md): P1 (202603163) làm toàn bộ T1–T8 trên `lo1`–`lo6`.
- **Bằng chứng:** [thư mục bài nộp](../../ket-qua/) · script [`src/batch_checks.py`](../../src/batch_checks.py), [`src/cross_lot_yaw.py`](../../src/cross_lot_yaw.py)

## Mốc đối chiếu (T1)

Frame Day 24 `s01f05`: dùng pre-label tốn `5,5` đơn vị công để khớp Day 24 v1, vẽ mới tốn `13,0`, tức tiết kiệm `57,7%` ([prelabel_report.md](../../ket-qua/prelabel_report.md)). Box `score < 0,60` gần như đều là box ma `E6` (`5/6`).

## Bảng 6 batch

| Batch | Chẩn đoán | Bằng chứng chính (trước → sau sửa) | Phép sửa giữ lại | QC (lỗi `chinh`/mẫu) | Quyết định |
|---|---|---|---|---|---|
| lo1 | `L-XY`, mọi class | `shift_gain` Car `+39,5%`, Cyclist `+64,7%` → `0,0%`; dò lưới mịn tối ưu `(−0,35; +0,35)` | `--dx -0.38 --dy 0.34` | `9/12` E6 (box ma trên cây, chung model) | Release |
| lo2 | `L-NONE` (model khác: không `pp_id`, không score, có Truck/Bus) | không chỉ số nào vượt ngưỡng; Cyclist thấp `h=1,48` nhưng điểm LiDAR không nhô quá nóc box | — | `1/8` E6 | Release |
| lo3 | `L-YAW` ở Cyclist | ghép cùng vật giữa các lô: Cyclist cùng/ngược `1/18` → `18/1`; `opp_ratio` `0,412` → `0,176` | `--class Cyclist --dyaw 3.14159` | `3/10` E6 | Release |
| lo4 | `L-SIZE` ở Car | Car `3,54×1,49×1,27`, `0%` đạt Bảng 4.3 → `4,14×1,74×1,49`, `61%`; `E3` `35,6%` → `0,7%` | `--class Car --scale-l/w/h 1.17 --keep-base` | `4/11` (3 E6, 1 E4) | Release |
| lo5 | `L-NONE` | Car `med_dz=+0,14`, Cyclist `+0,03`, `shift_gain=0` | — | `7/10` E6 (chung model) | Release |
| lo6 | `L-Z`, mọi class | Car `med_dz` `+0,52` → `+0,07`, `E2` `77,8%` → `30%`; Cyclist `+0,55` → `+0,10` | `--dz -0.45` | `4/9` E6 (chung model) | Release |

Ngân sách: `40/40` lượt mở ([audit_log.csv](../../ket-qua/audit_log.csv), `python scripts/audit_report.py`), chia `lo1 6 · lo2 4 · lo3 8 · lo4 7 · lo5 6 · lo6 9`. QC: `60` box, seed `random.seed("N05")`, mỗi lô `≥ 8` ([qc.csv](../../ket-qua/qc.csv), [decision.md](../../ket-qua/decision.md)). Phiếu lỗi: [TK-1](../../ket-qua/tickets/TK-1.md) … [TK-5](../../ket-qua/tickets/TK-5.md); báo cáo lỗi model: [model_defect_report.md](../../ket-qua/model_defect_report.md).

## Script cảnh báo đúng và nhầm

- Đúng: `lo1:L-XY`, `lo3:L-YAW`, `lo4:L-SIZE`, `lo6:L-Z` (`batch_report.json`).
- Nhầm: `lo6:L-YAW` (`0,37`, xe đạp làn ngược chiều; ghép chéo cho thấy Cyclist `lo6` cùng hướng lô khác) và `lo1:L-Z` sau sửa (box ma Cyclist trên bồn cây cao).
- Bỏ sót: lỗi ngữ nghĩa `E4`, `E5`, `E6` có nhiều điểm (cây, rào); `L-YAW` trên Car không đo được bằng so Car với Car.

## Điều nhóm bỏ sót

- Lúc đầu bác bỏ nhầm `lo3:L-YAW` vì tin 5 lượt soi camera (không box nào nằm trong cặp ghép; có thể đã đọc nhầm đầu–đuôi xe đạp) hơn chỉ số `0,41`. Ghép chéo cùng vật giữa các lô (`1/18`) mới cho thấy lỗi, và nhóm sửa trước khi khóa.
- Chưa xóa các box ma `E6` đã thấy (lo1 `9/12` mẫu QC là box ma); chưa quét `E5` (vật bị bỏ sót) trên 36 frame.

## Kết luận sau phản biện

_(Điền sau T7–T8: lỗi Coach công bố cho từng lô, câu hỏi bị chất vấn, giữ hay đổi quyết định và số liệu giải thích. Nếu đổi thì ghi `ket-qua/verdict_revised.json`.)_
