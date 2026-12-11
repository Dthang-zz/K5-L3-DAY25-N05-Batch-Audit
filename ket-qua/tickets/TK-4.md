# TK-4 · Box ma (E6) trên cây cối/dải phân cách và nhận nhầm class (E4) trên nhiều lô

- **Mã:** TK-4
- **Batch:** lo1, lo2, lo3, lo4, lo5, lo6
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** E6, E4
- **Hiện tượng:** Trong `40` lượt soi ngẫu nhiên và có chủ đích ở T4 (`ket-qua/audit_log.csv`), phát hiện tới `13` box ma `E6` (`32,5%` mẫu soi) đặt lên tán cây, bụi cây dải phân cách hoặc thân xe khác, kèm `2` ca nhận nhầm class `E4`; nhiều box ma dạng `Cyclist` có thuộc tính `score=None` nhưng chứa hàng trăm điểm LiDAR từ cây bụi (nên lọc bằng ngưỡng số điểm `pts < 5` không bắt được).
- **Bằng chứng:** `ket-qua/audit_log.csv` dòng 3, 5, 8, 13, 14, 18, 19, 23, 25, 26, 28, 30, 31, 32, 40; `ket-qua/script_note.md`. Các box `Cyclist` trên cây ở bồn cỏ cao gây nhiễu giả cho cả luật độ cao (`lo1:L-Z` sau sửa) lẫn luật hướng (`lo6:L-YAW`).
- **Ví dụ:**
  - `lo1 s05f39:p24` (`Cyclist`, `score=None`, `211` điểm trước sửa / `374` điểm sau sửa): đặt trùng bụi cây trên dải phân cách cao (`cam08`).
  - `lo3 s03f45:p3` (`Cyclist`, `score=0,27`, `74` điểm): đặt trên thân cây ven đường (`cam01`).
  - `lo4 s02f06:p25` (`Car`, `score=0,39`, chỉ `2` điểm): box ma giữa ngã tư (`cam01`).
  - `lo5 s02f33:p18` (`Pedestrian`, `score=0,41`, `68` điểm): box ma nằm trên nóc/kính lái ô tô trắng (`cam01`).
  - `lo2 s04f12:p17` (`Truck`, `score=None`, `1.596` điểm): xe con BMW X1/X3 bị gắn nhầm thành `Truck` (`E4` trên `cam08`).
- **Tác động:** Gây tốn công xóa cho annotator (`0,3` công/box theo T1), làm sai lệch các bộ đếm QC tự động ở các lô `lo3`, `lo5` và khiến `lo1` vẫn bị cảnh báo `L-Z` giả sau khi sửa xong `L-XY`.
- **Đề nghị:** Đội model nâng ngưỡng lọc điểm tin cậy tối thiểu (ví dụ `score ≥ 0,45` như đối chiếu ở T1: `5/6` box `score < 0,60` ở `s01f05` là box ma), bổ sung lọc hình dạng cụm điểm theo chiều cao liên tục từ đất (như luật `R_HANG_RAO_CAY` của Day 24) để loại cây/cột, và kiểm tra lại nguồn nhãn `Cyclist`/`Truck` có `score=None`.
- **Đã làm:** Giữ nguyên các box lẻ này để tránh đổi `box_id` trước bước rút mẫu QC ở T6 (`qc_sample.py`), chỉ ghi nhận bằng chứng vào nhật ký và phiếu lỗi để đội model xử lý triệt để ở bản phát hành tới.
