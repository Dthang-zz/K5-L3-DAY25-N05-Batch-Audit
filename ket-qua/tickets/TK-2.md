# TK-2 · Toàn bộ class Car ở lo4 bị thu nhỏ kích thước ~0,855x (L-SIZE)

- **Mã:** TK-2
- **Batch:** lo4
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-SIZE
- **Hiện tượng:** Toàn bộ `135/135` (`100%`) box `Car` trong `lo4` có kích thước nhỏ hơn ngưỡng dưới Bảng 4.3 (`3,8 × 1,7 × 1,4 m`), với trung vị `(l, w, h) = (3,54; 1,49; 1,27 m)` (`0%` đạt Bảng 4.3, `35,6%` dính cờ `E3`), trong khi `Cyclist` cùng lô vẫn bình thường (`1,90 × 0,68 × 1,77 m`, `96,7%` đạt Bảng 4.3).
- **Bằng chứng:** `ket-qua/batch_report.json` (`batch_rule_size`: `in_table_4_3_car = 0.0`, `median_lwh_car = [3.54, 1.486, 1.274]`, `e3_rate_car = 0.356`); `ket-qua/audit_log.csv` dòng 16–17 (Vòng 2) và dòng 35–36 (Vòng 3). Trên camera `cam01` và góc nhìn cạnh (side view), đáy hộp vẫn bám sát mặt đường (`med_dz = +0,09 m`) nhưng nóc hộp bị tụt thấp cắt ngang cửa sổ xe và đầu/đuôi hộp bị hụt hẳn khỏi cản xe.
- **Ví dụ:** `s03f52:p42` (`Car`, `score=0,96`, SUV trắng trên `cam01`, kích thước gốc `3,41 × 1,54 × 1,31 m`, cụm điểm nóc và đuôi xe tràn ngoài hộp) và `s04f27:p10` (`Car`, `score=0,95`, sedan đỏ trên `cam01`, `3,66 × 1,48 × 1,23 m`); sau sửa xác minh ở `s04f27:p3` (`4,37 × 1,85 × 1,47 m`, `549` điểm) và `s02f06:p31` (`4,12 × 1,83 × 1,53 m`, `486` điểm trên `cam05`).
- **Tác động:** Làm hỏng toàn bộ `135` box `Car` (`79,4%` tổng số box của `lo4`), chắc chắn không đạt ngưỡng IoU BEV/3D khi huấn luyện hoặc nghiệm thu nếu Release bản gốc.
- **Đề nghị:** Đội model rà soát hệ số scale/anchor hoặc bước hậu xử lý kích thước riêng cho class `Car` trên nhánh xuất pre-label `lo4`.
- **Đã làm:** Nhóm đã phóng kích thước riêng class `Car` giữ nguyên đáy bằng `scripts/fix_lot.py --class Car --scale-l 1.17 --scale-w 1.17 --scale-h 1.17 --keep-base` vào `ket-qua/lo4_fixed.json` (`fix_log.csv` dòng 2), đưa `in_table_4_3` từ `0,00 → 0,61`, giảm `E3` từ `35,6% → 0,7%` và kiểm tra trực quan đạt yêu cầu trên `s04f27:p3`, `s02f06:p31`.
