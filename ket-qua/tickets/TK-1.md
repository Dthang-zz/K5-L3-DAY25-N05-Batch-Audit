# TK-1 · Toàn bộ lô lo1 bị dịch lệch tâm theo mặt bằng XY (L-XY)

- **Mã:** TK-1
- **Batch:** lo1
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-XY
- **Hiện tượng:** Toàn bộ 220 box trong `lo1` (`142 Car`, `69 Cyclist`, `9 Pedestrian`) bị dịch chuyển hệ thống lệch khỏi cụm điểm LiDAR vật thể khoảng `(+0,38; -0,34 m)` trên mặt bằng XY; khi dịch ngược `(-0,38; +0,34 m)` số điểm LiDAR lọt trong box (với `score ≥ 0,45` hoặc `None`) tăng `+51,3%` (`26.884 → 40.684`).
- **Bằng chứng:** `ket-qua/batch_report.json` (`batch_rule_xy`: `Car shift_gain = +0,395` tại `[-0,50; +0,25]`, `Cyclist shift_gain = +0,647` tại `[-0,25; +0,50]`); `ket-qua/audit_log.csv` dòng 1–2 (Vòng 2) và dòng 29 (Vòng 3). Trên `cam08` và `cam01`, đường viền hộp bị trôi hẳn sang một bên sườn và cốp xe trong khi cụm điểm xe thật tràn ra ngoài ở góc nhìn BEV.
- **Ví dụ:** `s04f15:p12` (`Car`, `score=0,84`, xe Buick đen trên `cam08`, tọa độ gốc `x=-17,50, y=-3,28`, điểm xe tràn ra ngoài biên hộp) và `s03f49:p9` (`Car`, xe Mercedes đen trên `cam01`, `x=18,22, y=-0,42`, chỉ còn `19` điểm lọt vào hộp trước khi sửa); sau sửa xác minh ở `s01f29:p2` (`Car`, sedan trắng trên `cam01`, số điểm trong box tăng từ `547 → 967` điểm).
- **Tác động:** Ảnh hưởng 100% (`220/220` box) của `lo1`, làm giảm nặng IoU 3D và tăng tỷ lệ box thiếu điểm `E6` (`Car 8,5%`, `Cyclist 5,8%`) nếu Release nguyên trạng.
- **Đề nghị:** Đội model và kỹ thuật quy trình kiểm tra lại phép biến đổi/hiệu chỉnh tọa độ XY giữa hệ LiDAR và đầu ra pre-label của `lo1` trước khi đóng gói.
- **Đã làm:** Nhóm đã sửa đồng loạt toàn lô bằng `scripts/fix_lot.py --dx -0.38 --dy 0.34` vào `ket-qua/lo1_fixed.json` (`fix_log.csv` dòng 1), đưa `shift_gain` về `0,0%` và `E6` của `Cyclist` về `0,0%`; xác minh Vòng 3 trên `s01f29:p2` khớp khít thân xe.
