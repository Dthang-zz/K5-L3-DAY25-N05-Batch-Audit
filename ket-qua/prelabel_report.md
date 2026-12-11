# Pre-label có tiết kiệm công không · Nhóm N05

Frame Day 24 đã đo: `s01f05` · bản CSV sau khi sửa: `local/t1_final.csv` · lệnh: `python scripts/prelabel.py cost local/t1_pre.csv local/day24_v1.csv --frame s01f05` (Task CVAT `94`, Job `98`, xử lý 10 box đầu `pp_id` `0`–`9` và giữ nguyên 6 box cuối `pp_id` `10`–`15` để đo phần công còn lại).

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa | 12 | 4 | 0 | 0 | 2,0 |
| pre-label → Day 24 v1 | 7 | 4 | 5 | 2 | 5,5 |
| bản bạn sửa → Day 24 v1 | 11 | 0 | 5 | 2 | 3,5 |

- **Vật có thật model bỏ sót (`E5`) ghi nhận trên `s01f05`:**
  1. `Truck` tại `(12.50, 17.75, -0.36)`, khoảng cách `21,7 m` (nhìn thấy trên `cam03`/`cam05`/`cam09`).
  2. `Car` bị che khuất (`occluded=1`) tại `(14.12, -43.55, -1.26)`, khoảng cách `45,8 m` (trên `cam01`/`cam06`).
- **Vẽ mới toàn bộ tốn 1 × số box.** Với frame `s01f05` (bản `Day 24 v1` có `13` box chuẩn trong `≤ 50 m`), vẽ mới từ đầu tốn **`13,0`**. Dùng pre-label chỉ tốn **`5,5`** công sửa, tiết kiệm được **`7,5` đơn vị công (`57,7%`)**. Sau khi xử lý 10 box đầu (`2,0` công sửa), phần việc còn lại khớp `Day 24 v1` là `3,5` (`5` box ma cần xóa ở nhóm `pp_id` 10–15 + `2` vật bỏ sót cần vẽ thêm).

Một lỗi `checks.py` bắt được: `E1` ngược hướng `180°` qua `R_HUONG_XE` (bắt đúng `p3`, `p6`), `E2` lệch đáy ở `p6, p10` (`R_DAY`), `E3` hụt kích thước ở `p1, p4, p5, p10` (`R_KHUNG_CHUAN`) và `E6` box ma bụi cây ở `p11, p12` (`R_HANG_RAO_CAY`). · Một lỗi nó bỏ sót: bỏ sót hoàn toàn 2 ca `E5` (`Truck` `21,7 m` và `Car` `45,8 m` do script chỉ kiểm được box đã vẽ), bỏ sót `E6` ở `p13` (`Cyclist` ma `37,3 m`), `p15` (`Pedestrian` ma `21,8 m`) và `p16` (`Car` ma `21,1 m`), đồng thời báo nhầm `E1` ở `p9` và `E6` ở `p7`.

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---|---|
| `s01f05` | `p2` (`pp_id=1`) | Car | 0,96 | Cách `14,7 m`, có `607` điểm LiDAR; vị trí, kích thước (`4,44 × 1,81 × 1,42 m`) và yaw khớp xe trắng phía trước trên `cam01`/`cam03`, giữ nguyên không cần sửa. |
| `s01f05` | `p8` (`pp_id=7`) | Car | 0,78 | Cách `17,0 m`, có `432` điểm LiDAR; đáy `-1,59 m` sát mặt đất `-1,71 m`, kích thước `4,09 × 1,82 × 1,47 m` khớp xe trên `cam05`/`cam09`, giữ nguyên. |
| `s01f05` | `p1` (`pp_id=0`) | Car | 0,96 | Cách `31,2 m`, có `143` điểm LiDAR; tâm và yaw `1,58 rad` khớp xe trên `cam05`/`cam09` (chỉ cần nới nhẹ chiều rộng từ `1,67 m` lên `1,78 m`). |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---|---|
| `s01f05` | `p11` (`pp_id=10`) | Cyclist | 0,57 | Điểm tin cậy thấp (`0,57`), đặt trên bụi cây dải phân cách tại `17,8 m` (`base = -1,01 m` cao hơn nền `-1,24 m`), thực tế là box ma `E6` phải xóa. |
| `s01f05` | `p16` (`pp_id=15`) | Car | 0,51 | Điểm tin cậy sát ngưỡng (`0,51`), đáy lơ lửng (`base = -1,18 m`), yaw xiên `2,88 rad` lệch trục đường, thực tế là box ma `E6` phải xóa. |
| `s01f05` | `p10` (`pp_id=9`) | Car | 0,63 | Điểm tin cậy thấp (`0,63`) ở `26,2 m`: vừa ngược hướng `180°` (`E1`), vừa lơ lửng (`base = -1,30` vs nền `-1,69 m`, `E2`) và hụt dài `l = 3,71 m` (`E3`). |

Tôi tin model ở class `Car` trong tầm gần (`< 20 m`) khi `pp_score ≥ 0,75` (đám mây điểm dày `> 250` điểm giúp định vị tâm chính xác), nhưng luôn phải kiểm lại **hướng yaw** (dễ ngược `180°` như `p3`, `p6`, `p10`) và lọc kỹ các box có `pp_score < 0,60` (5/6 box ở nhóm `pp_id` 10–15 có score `0,51–0,57` đều là box ma `E6`); đồng thời không được chủ quan bỏ qua kiểm tra vật sót `E5` trên ảnh camera.
