# TK-5 · Toàn bộ Cyclist ở lo3 ngược hướng 180° (L-YAW)

- **Mã:** TK-5
- **Batch:** lo3
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-YAW
- **Hiện tượng:** `38/38` box `Cyclist` trong bán kính 50 m của `lo3` quay ngược khoảng `175°` so với cùng vật ở frame liền kề của các lô khác (cùng/ngược `1/18` cặp ghép), trong khi `Car` của `lo3` vẫn cùng hướng (`26/7`, như các lô khác).
- **Bằng chứng:** `python src/cross_lot_yaw.py data`: `lo1:s03f49 ~ lo3:s03f45` Cyclist `0/6`, `lo3:s03f45 ~ lo4:s03f52` `1/5`, `lo3:s03f45 ~ lo6:s03f57` `0/6`, `lo3:s04f59 ~ lo5:s04f58` `0/1`; các cặp không có `lo3` (`lo1~lo6` hai cặp, `lo1~lo4`, `lo4~lo6`) là `20/2`. `ket-qua/batch_report.json` (`batch_rule_yaw`: `7/17 = 0,412`, so với `lo1 0,26`, `lo4 0,20`, `lo5 0,13`). Tỉ lệ yaw `Cyclist` trong `(0, π)` là `0,42`, các lô khác `0,59–0,69`. 5 lượt soi camera ở T4 (`audit_log.csv` dòng 7, 11, 12, 33, 34) được đọc là đúng hướng nhưng không box nào nằm trong cặp ghép; nhóm ghi lại mâu thuẫn này ở slide 4.
- **Ví dụ:** `s03f45:p10` (yaw `3,16`) ứng với `lo1 s03f49:p3` (yaw `6,20`, lệch `174°`, tâm cách `0,51 m`); `s03f45:p29` (yaw `3,26`) ứng với `lo1 s03f49:p4` (yaw `0,15`, lệch `178°`); `s04f59:p1` (yaw `0,02`) ứng với `lo5 s04f58:p7` (yaw `3,20`, lệch `177°`).
- **Tác động:** Toàn bộ `38` box `Cyclist` của `lo3` lệch yaw > 10°, tức `38 × 0,5 = 19` đơn vị công sửa nếu Release bản gốc; model dự đoán chuyển động / hướng đi của người đi xe đạp sẽ học ngược.
- **Đề nghị:** Đội model kiểm tra bộ phân loại hướng (direction classifier) và quy ước yaw đầu ra riêng của class `Cyclist` trên lần chạy sinh `lo3`; thêm bài kiểm tra so hướng cùng vật giữa các lần chạy trên frame liền kề.
- **Đã làm:** `python scripts/fix_lot.py data/lo3/prelabel.json --out ket-qua/lo3_fixed.json --class Cyclist --dyaw 3.14159` (`fix_log.csv` dòng 4). Sau sửa: `opp_ratio` `0,176`, ghép chéo `Cyclist` `18/1`, `batch_report_sau_sua.json` không còn cờ ở `lo3`. Box ma `Cyclist` của `lo3` (`s03f45:p3`, `p4`) vẫn để lại, đã ghi ở TK-4.
