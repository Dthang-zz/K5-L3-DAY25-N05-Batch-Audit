# Kế hoạch kiểm định · Nhóm N05

- **Phạm vi dữ liệu (theo `check_setup.py --data data --counts`):** 6 lô (`lo1`–`lo6`), mỗi lô 6 frame:
  - `lo1`: 220 box (`Car: 142`, `Cyclist: 69`, `Pedestrian: 9`)
  - `lo2`: 145 box (`Bus: 4`, `Car: 82`, `Cyclist: 34`, `Pedestrian: 14`, `Truck: 11`) — lô duy nhất có `Bus` và `Truck`
  - `lo3`: 183 box (`Car: 138`, `Cyclist: 38`, `Pedestrian: 7`)
  - `lo4`: 170 box (`Car: 135`, `Cyclist: 30`, `Pedestrian: 5`)
  - `lo5`: 182 box (`Car: 123`, `Cyclist: 49`, `Pedestrian: 10`)
  - `lo6`: 192 box (`Car: 128`, `Cyclist: 59`, `Pedestrian: 5`)

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 (`L-Z` — Sai độ cao):** Có ít nhất một lô bị dịch chuyển hệ thống theo trục `z` trên cả một class (lơ lửng trên mặt đường hoặc chìm xuống nền) do lệch calibration độ cao hoặc offset dự đoán của model.
  - **Bác bỏ nếu:** với mọi class có `n ≥ 5` (trong tầm `≤ 50 m`), độ lệch trung vị so với mặt đất cục bộ `|median(base - ctx.ground_z)| ≤ 0,20 m`, độ lệch trung vị đáy so với `REF_BASE` `≤ 0,25 m`, và tỉ lệ box dính cờ `E2` `< 20%`.
- **H2 (`L-SIZE` — Sai kích thước):** Có ít nhất một lô bị co giãn hệ số kích thước `(l, w, h)` đồng loạt trên cả một class (làm box hụt đầu/đuôi hoặc phình to bất thường, hoặc vẫn lọt khoảng rộng Bảng 4.3 nhưng lệch hẳn so với 5 lô còn lại).
  - **Bác bỏ nếu:** với mọi class có `n ≥ 5`, tỉ lệ box đạt Bảng 4.3 `≥ 80%` (tỉ lệ cờ `E3` `< 20%`) **và** trung vị `(l, w, h)` của từng class không lệch quá `8%` so với trung vị chung của 6 lô (và với `Car` không lệch quá `8%` so với kích thước điển hình `4,42 × 1,80 × 1,55 m`).
- **H3 (`L-XY` — Lệch vị trí trên mặt bằng):** Có ít nhất một lô bị dịch tâm box theo mặt bằng `(x, y)` hoặc trục thân xe `(u, v)` làm đám mây điểm LiDAR nằm lệch về một biên hoặc rơi ra ngoài box.
  - **Bác bỏ nếu:** với mọi class có `n ≥ 5`, độ lệch trung vị giữa tâm điểm bên trong box (`ctx.points_in`) và tâm box không chênh quá `0,25 m` so với trung vị chung các lô còn lại, **và** tỉ lệ box thiếu điểm `E6` (`< 5` điểm) `< 20%`.
- **H4 (`L-YAW` — Ngược hướng cả class):** Có ít nhất một lô bị đảo ngược hướng yaw (`~180°`) hàng loạt trên một class (đặc biệt ở `Cyclist` hoặc `Car`, dựa trên dấu hiệu ở T1 nơi model dễ đảo `180°`).
  - **Bác bỏ nếu:** tỉ lệ `Cyclist` quay ngược (`> 135°`) so với `Car` gần nhất trong bán kính `8 m` dưới `30%`, **và** khi mở kiểm tra trực tiếp ảnh camera trên CVAT ở các lô không có cờ vẫn không thấy hiện tượng quay ngược đầu lặp lại trên `≥ 2` box cùng class.
- **Lưu ý mẫu nhỏ:** Ở `lo2` (`Bus: 4`), `lo4` (`Pedestrian: 5`), `lo6` (`Pedestrian: 5`), các class có `n < 5` trong bán kính `50 m` không đủ tin cậy thống kê để kết luận lỗi cả lô nếu không có bằng chứng trực quan rõ ràng trên CVAT.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box (`z − h/2`) & độ lệch mặt đất (`base − ctx.ground_z`) | Tất cả class có `n ≥ 5` | `REF_BASE` và mặt đất quanh box (`ctx.ground_z`) | `|median(base − ground_z)| > 0,25 m` hoặc `|median(base) − REF_BASE| > 0,25 m` (kèm tỉ lệ `E2 ≥ 25%`) |
| Trung vị `(l, w, h)` & tỉ lệ trong Bảng 4.3 | Tất cả class có `n ≥ 5` | Bảng 4.3 (`SIZES`), Car điển hình (`4,42×1,80×1,55`) & trung vị 6 lô | Tỉ lệ ngoài Bảng 4.3 `> 20%` hoặc trung vị một chiều lệch `> 10%` so với trung vị 6 lô |
| Độ lệch tâm điểm LiDAR trong box (`ctx.points_in`) theo `(x, y)` và `(u, v)` | Tất cả class có `n ≥ 5` | Tâm hình học box `(0, 0)` và phân bố chung của 6 lô | Độ lệch trung vị chênh `> 0,25 m` so với các lô còn lại hoặc tỉ lệ `E6` (`< 5` điểm) `> 25%` |
| Tỉ lệ `Cyclist` quay ngược (`yaw_diff > 135°`) so với `Car` gần nhất (`≤ 8 m`) | `Cyclist` (có `Car` lân cận `n ≥ 5`) | Hướng yaw `Car` lân cận trong `ctx.neighbors(box, 8.0)` | Tỉ lệ quay ngược `≥ 30%` (chỉ là dấu hiệu, bắt buộc xác nhận ảnh camera `≥ 2` lần) |
| Tỉ lệ cờ từng box theo mã `E2`, `E3`, `E6` (và theo khoảng cách `<15m`, `15–30m`, `30–50m`) | Tất cả class | Phân bố giữa 6 lô | Tỉ lệ cờ một mã `E` trên class có `n ≥ 5` vượt `25%` và cao gấp đôi mức nền các lô khác |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 3 | 2 | 2 | 7 |
| lo2 | 0 | 3 | 2 | 2 | 7 |
| lo3 | 0 | 3 | 2 | 2 | 7 |
| lo4 | 0 | 3 | 2 | 1 | 6 |
| lo5 | 0 | 3 | 2 | 2 | 7 |
| lo6 | 0 | 3 | 2 | 1 | 6 |
| **Cộng** | **0** | **18** | **12** | **10** | **40** |

Cách rút box:
- **Vòng 2 (18 lượt + quỹ dự phòng khi cần):** Với lô bị script cảnh báo, chọn **tối đa 3 box** bị gắn cờ nặng/rõ nhất thuộc class bị nghi ngờ (ưu tiên phân bố ở các frame khác nhau và trong khoảng `< 30 m` có mật độ LiDAR cao để đối chiếu camera rõ nét). Với lô không bị cảnh báo, dùng `random.seed("N05")` rút **2–3 box ngẫu nhiên** (ưu tiên `Cyclist` và `Car`) để kiểm tra các lỗi script khó thấy như `L-YAW` hay `L-OTHER`.
- **Vòng 3 (12 lượt):** Sau khi chạy `fix_lot.py`, mở **ít nhất 2 box khác** (chưa mở ở Vòng 2) trên mỗi lô để xác nhận phép sửa khớp điểm LiDAR và ảnh camera, không làm hỏng box vốn đúng.
- *(Ghi chú: T1 đã thực hiện trên frame `s01f05` của Day 24, không mở box thuộc `lo1`–`lo6` nên `T1 đã mở = 0`)*.

## 4. Khi nào dừng, khi nào kết luận

- **Script cảnh báo một batch:** mở tối đa **3 box** ở Vòng 2, xem góc nhìn bên (side view), BEV và **ảnh camera** để xác nhận trước khi sửa cả batch. Nếu cả 3 box đều thể hiện cùng một độ lệch trùng khớp số đo của script thì dừng soi thêm ở Vòng 2 (tiết kiệm ngân sách cho Vòng 3 xác minh sau sửa). Nếu các box không thống nhất hoặc chỉ là lỗi lẻ thì dùng thêm tối đa 1–2 lượt từ quỹ dự phòng để phân định `L-NONE` hay `Hold`.
- **Coi batch không có lỗi hàng loạt (`L-NONE`) khi:** không có chỉ số cấp class (`n ≥ 5`) vượt ngưỡng ở mục 2 (hoặc cảnh báo do báo giả từ vài điểm nhiễu/mẫu ít), **và** vẫn mở ngẫu nhiên **2–3 box** ở các frame/class khác nhau (kể cả `Cyclist` xem ảnh camera) thấy không lặp cùng một lỗi có hệ thống.
- **Kết luận là lỗi hàng loạt (`L-*`) khi:** có chỉ số trong `batch_report.json` vượt ngưỡng trên một class đủ mẫu (`n ≥ 5`) và lệch rõ so với các lô còn lại **đồng thời** xác nhận được trực quan trên CVAT qua `≥ 2–3` box (cả trên point cloud và ảnh camera), có thể định lượng được tham số sửa (`dz`, `dx/dy`, `scale`, `dyaw`) hoặc chứng minh không sửa được để gán `Rework`.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- thay đổi 14:15: Giữ nguyên tổng ngân sách 40 lượt, điều chỉnh phân bổ thực tế theo lô thành `lo1: 6, lo2: 4, lo3: 8, lo4: 7, lo5: 6, lo6: 9` (thay cho `7, 7, 7, 6, 7, 6`) vì `lo3` và `lo6` đều bị `batch_rule_yaw` gắn cờ `L-YAW` nên cần thêm lượt soi camera để xác nhận/bác bỏ, và `lo4` cần soi thêm 2 xe thật do 2 lượt đầu rơi vào box ma `E6`; bù lại giảm lượt dự phòng ở `lo2` (chỉ mở 4 lượt) và `lo1, lo5` (mỗi lô 6 lượt).
- thay đổi 14:50: `lo3` đổi từ `L-NONE` sang `L-YAW` ở `Cyclist` và sửa bằng `--class Cyclist --dyaw 3.14159` vì `src/cross_lot_yaw.py` (chỉ đọc số liệu nhãn, không tốn lượt) cho thấy `Cyclist` `lo3` ngược cùng vật ở `lo1/lo4/lo5/lo6` `18/19` cặp trong khi `Car` vẫn cùng hướng; giả thuyết H4 không bị bác bỏ như kết luận ban đầu (kết luận cũ dựa trên 5 lượt soi camera không nằm trong cặp ghép). Không mở thêm box, tổng vẫn `40/40`; QC rút lại cùng seed `N05`.
