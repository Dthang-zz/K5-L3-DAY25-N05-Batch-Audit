# Báo cáo cá nhân · Day 25 · 202603163 · Tạ Đức Thắng (P1)

## Phần việc

Làm một mình nên giữ cả 5 vai trong [TEAM.md](../../TEAM.md):

- T1: đo công sửa trên frame Day 24 `s01f05` ([prelabel_report.md](../../ket-qua/prelabel_report.md)).
- T2: lập và push [audit_plan.md](../../ket-qua/audit_plan.md) (4 giả thuyết, chia 40 lượt).
- T3: viết `batch_rule_base`, `batch_rule_size`, `batch_rule_xy`, `batch_rule_yaw` trong [`src/batch_checks.py`](../../src/batch_checks.py) và [`src/cross_lot_yaw.py`](../../src/cross_lot_yaw.py); ghi [script_note.md](../../ket-qua/script_note.md).
- T4: mở 40 box, sửa `lo1`, `lo3`, `lo4`, `lo6` bằng `fix_lot.py`, ghi [audit_log.csv](../../ket-qua/audit_log.csv) và [fix_log.csv](../../ket-qua/fix_log.csv).
- T5: [model_defect_report.md](../../ket-qua/model_defect_report.md), phiếu TK-1 … TK-5.
- T6: QC 60 box, [decision.md](../../ket-qua/decision.md), [diagnosis.json](../../ket-qua/diagnosis.json).

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Pre-label đáng dùng: `5,5` công so với `13,0` vẽ mới | `5/6` box `score < 0,60` là box ma; 3 xe ngược `180°` (`p3`, `p6`, `p10`) | Luôn kiểm hướng yaw và lọc box score thấp |
| Lô của tôi ở vòng 1 (đọc báo cáo) | `lo1 L-XY`, `lo4 L-SIZE`, `lo6 L-Z`; cờ `L-YAW` ở `lo3`, `lo6` cần xác nhận | `shift_gain` lo1 `+39,5%/+64,7%`; lo4 Car `0%` Bảng 4.3; lo6 Car `med_dz=+0,52` | Mở tối đa 3 box mỗi lô bị cờ, xem camera |
| Lô của tôi ở vòng 2 (mở box, sửa) | Sửa `lo1 dx/dy`, `lo4 scale 1,17`, `lo6 dz −0,45` | `s04f15:p12` điểm tràn ra ngoài box; `s03f52:p42` hụt nóc; `s03f57:p1` bay `+0,36 m` | Chạy lại `batch_checks.py --fixed`, mở 2 box khác để xác minh |
| Lô của tôi ở vòng 3 (xác minh) | Ba phép sửa giữ lại; sau đó thêm `lo3 dyaw π` | `s01f29:p2` từ `547` lên `967` điểm; lo6 Car `med_dz` `+0,07` | Ghép chéo cùng vật giữa các lô cho `lo3` |
| Một cảnh báo của script mà tôi cho là nhầm | `lo6:L-YAW` (`0,37`) | Cyclist `lo6` cùng hướng cùng vật ở `lo1`/`lo4` `16/2` | Nâng ngưỡng hoặc dùng ghép chéo thay chỉ số cặp Cyclist–Car |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Cyclist `lo3 s03f45:p10` | Ngược `174°` với cùng xe đạp ở `lo1 s03f49:p3` (tâm cách `0,51 m`) | Sửa cả class bằng `--dyaw 3.14159` |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: tôi đổi `lo3` từ `L-NONE` sang `L-YAW` ở Cyclist trước khi khóa. 5 lượt soi camera lúc đầu kết luận đúng hướng, nhưng ghép chéo cùng vật cho `1` cùng / `18` ngược trong khi Car `lo3` vẫn cùng hướng. Tôi còn phân vân vì sao camera cho kết luận khác; bài học là đọc đầu–đuôi xe đạp trên camera kém tin cậy hơn so số giữa các lô.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?** Lỗi một box chỉ ở vài box và không có hướng chung (ví dụ box ma `E6` trên cây ở mọi lô). Lỗi cả lô là cùng một độ lệch, cùng hướng, trên gần hết một class trong một lô, và lệch rõ so với các lô khác của cùng model, nên sửa được bằng một phép biến đổi. Ví dụ `L-Z` ở `lo6`: trung vị `base − ground_z` của Car là `+0,52 m` (`E2` `77,8%`, `n=128`) và Cyclist `+0,55 m`, trong khi Car ở `lo2`–`lo5` chỉ `+0,05..+0,14 m`. Người khác chạy `python src/batch_checks.py data` là thấy đúng số này.
2. **Sau một phép sửa, bằng chứng nào cho giữ hay hoàn tác?** Giữ khi chỉ số của lỗi về mức của các lô sạch mà không làm xấu chỉ số khác. Ở `lo4` sau `scale 1,17 --keep-base`, Car từ `0%` lên `61%` đạt Bảng 4.3 (lô khác `0,53–0,69`), `E3` từ `35,6%` xuống `0,7%`, `med_dz` vẫn `+0,09`. Ở `lo1`, độ dịch tốt nhất trên tệp đã sửa về `(0; 0)`. Xác minh trên box khác với box dùng để đo: `lo4 s04f27:p3` (`549` điểm, ôm khít từ cản tới nóc) và `s02f06:p31`. Nếu chỉ số xấu đi thì đưa bản thử ra khỏi `ket-qua/` và hoàn tác.
3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC?** Xem hết 7 box, chọn **Hold** (kèm `root_cause`) và ghi `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"` cho lô đó trong `ket-qua/diagnosis.json`, đồng thời ghi lý do trong `decision.md`. Giữ Hold đến lúc nộp; không đổi lô đó trong `verdict_revised.json`.
