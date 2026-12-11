# TK-3 · Toàn bộ lô lo6 bị nâng độ cao khỏi mặt đường ~+0,52 m (L-Z)

- **Mã:** TK-3
- **Batch:** lo6
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-Z
- **Hiện tượng:** Toàn bộ `192` box ở cả 3 class trong `lo6` đều bị dịch lên cao theo trục `z` so với mặt đường thực tế: trung vị độ lệch đáy `med_dz = +0,518 m` ở `Car` (`77,8%` dính cờ `E2`), `+0,555 m` ở `Cyclist` (`71,4%` dính `E2`), và `+0,873 m` ở `Pedestrian` (`80,0%` dính `E2`).
- **Bằng chứng:** `ket-qua/batch_report.json` (`batch_rule_base`); `ket-qua/audit_log.csv` dòng 23–28 (Vòng 2) và dòng 38–40 (Vòng 3). Trên ảnh camera `cam01` và hình chiếu mặt bên, cạnh đáy của cuboid lơ lửng ngang thân/nắp cốp xe, để lọt toàn bộ phần bánh và gầm xe ra ngoài đáy hộp.
- **Ví dụ:** `s03f57:p1` (`Car`, Mercedes đen trên `cam01`, `z=-0,72, h=1,48`, `base=-1,46 m` lơ lửng hơn `ground_z=-1,82 m` tới `+0,36 m`, chỉ lọt `43` điểm nóc/kính vào hộp) và `s01f43:p10` (`Car`, `score=0,97`, Mercedes trắng trên `cam01`, gốc `z=-0,56`, `base=-1,29 m` so với `ground_z=-1,81 m` lệch `+0,52 m`); sau sửa hạ xuống `-0,45 m` thì `s01f43:p10` chạm nền (`base=-1,74 m`, `1.569` điểm trong hộp).
- **Tác động:** Làm hỏng toàn bộ `192/192` box của `lo6` theo phương thẳng đứng `z` (dù BEV IoU không thấy nhưng 3D IoU giảm mạnh và không dùng được cho bài toán mặt đường).
- **Đề nghị:** Đội model và cảm biến kiểm tra lại tham số bù chiều cao gắn LiDAR (`z_offset`) hoặc độ cao mặt đất tham chiếu (`delta_z` / `ground_mode`) của pipeline chạy trên `lo6`.
- **Đã làm:** Nhóm đã dịch toàn lô xuống bằng `scripts/fix_lot.py --dz -0.45` vào `ket-qua/lo6_fixed.json` (`fix_log.csv` dòng 3), đưa `Car med_dz` từ `+0,52 → +0,07 m` (`E2` giảm `77,8% → 30,0%`) và xác minh chạm nền trên `s04f47:p3`, `s01f43:p10`.
