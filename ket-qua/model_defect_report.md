# Báo cáo lỗi model · Nhóm N05

## 1. Tóm tắt

Trong 6 lô pre-label (`1080` box `≤ 50 m`), có **4 lô mắc lỗi cả lô rõ rệt** (`lo1`: `L-XY` dịch tâm mặt bằng toàn lô; `lo3`: `L-YAW` toàn bộ `38` box `Cyclist` ngược `180°`; `lo4`: `L-SIZE` thu nhỏ toàn bộ `135` box `Car` về `~0,855×`; `lo6`: `L-Z` toàn lô bay cao `+0,52..+0,55 m` khỏi mặt đường) và **2 lô không có lỗi cả lô** (`lo2`, `lo5` — `L-NONE`). `lo3` lúc đầu bị bác bỏ nhầm sau 5 lượt soi camera, rồi được xác nhận bằng ghép chéo cùng vật giữa các lô (`src/cross_lot_yaw.py`: `Cyclist` `lo3` ngược lô khác `18/19` cặp, `Car` vẫn cùng hướng). Ngoài ra, nhiều lô cùng xuất hiện lỗi lẻ lặp lại ở model là **box ma `E6` trên cụm cây bụi/bồn hoa dải phân cách** (`13/40` lượt soi T4) và nhận nhầm class `E4`. Nhóm đã áp dụng phép sửa hàng loạt bằng `scripts/fix_lot.py` cho `lo1` (`dx=-0,38, dy=+0,34`), `lo3` (`dyaw=π` cho `Cyclist`), `lo4` (`scale 1,17` cho `Car` với `--keep-base`) và `lo6` (`dz=-0,45`), giúp tổng số cờ cấp box giảm từ `516` xuống `394` (`-23,6%`).

## 2. Lỗi theo class × khoảng cách × batch

Số liệu đo tự động theo 3 luật cấp box (`E2`: đáy lệch mặt đất `> 0,3 m`; `E3`: kích thước lệch `> 15%` ngoài Bảng 4.3; `E6`: `< 5` điểm LiDAR trong box) trên dữ liệu gốc (`ket-qua/flags.csv` / `src/batch_checks.py`), kèm trạng thái sau sửa (`ket-qua/batch_report_sau_sua.json`):

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | `10/29 (34%)` `[E2:9,E6:2]` | `22/55 (40%)` `[E2:18,E3:1,E6:6]` | `24/57 (42%)` `[E2:23,E6:4]` | `flags.csv` (sau sửa `E6` còn `5`) |
| lo1 | Cyclist | `7/9 (78%)` `[E2:7]` | `23/35 (66%)` `[E2:21,E6:2]` | `8/25 (32%)` `[E2:7,E6:2]` | `flags.csv` (sau sửa `E6` còn `0`) |
| lo1 | Pedestrian | `0/1 (0%)` | `2/3 (67%)` `[E2:2,E3:1,E6:1]` | `4/5 (80%)` `[E2:3,E6:1]` | `flags.csv` (sau sửa `E6` còn `0`) |
| lo2 | Car | `1/17 (6%)` `[E2:1]` | `3/17 (18%)` `[E2:3]` | `4/27 (15%)` `[E2:3,E3:1]` | `flags.csv` (`batch_checks.py`) |
| lo2 | Truck | `0/3 (0%)` | `1/3 (33%)` `[E2:1]` | `0/2 (0%)` | `flags.csv` (`batch_checks.py`) |
| lo2 | Bus | `0/0 (-)` | `0/0 (-)` | `1/2 (50%)` `[E3:1]` | `flags.csv` (`batch_checks.py`) |
| lo2 | Cyclist | `0/3 (0%)` | `5/16 (31%)` `[E2:4,E3:4]` | `4/11 (36%)` `[E2:1,E3:4]` | `flags.csv` (`batch_checks.py`) |
| lo2 | Pedestrian | `1/3 (33%)` `[E2:1]` | `0/5 (0%)` | `1/5 (20%)` `[E2:1,E6:1]` | `flags.csv` (`batch_checks.py`) |
| lo3 | Car | `4/31 (13%)` `[E2:3,E3:1]` | `6/43 (14%)` `[E2:5,E6:2]` | `23/64 (36%)` `[E2:22,E6:2]` | `flags.csv` (`batch_checks.py`) |
| lo3 | Cyclist | `4/9 (44%)` `[E2:4]` | `5/15 (33%)` `[E2:5]` | `6/14 (43%)` `[E2:6]` | `flags.csv` (`batch_checks.py`) |
| lo3 | Pedestrian | `0/0 (-)` | `1/3 (33%)` `[E2:1]` | `2/4 (50%)` `[E2:1,E3:1]` | `flags.csv` (`batch_checks.py`) |
| lo4 | Car | `17/28 (61%)` `[E2:10,E3:15]` | `24/51 (47%)` `[E2:14,E3:18,E6:4]` | `24/56 (43%)` `[E2:12,E3:15,E6:5]` | `flags.csv` (sau sửa `E3` còn `1/135`, `E6` còn `3`) |
| lo4 | Cyclist | `3/4 (75%)` `[E2:3]` | `10/16 (62%)` `[E2:10]` | `1/10 (10%)` `[E2:1]` | `flags.csv` (`batch_checks.py`) |
| lo4 | Pedestrian | `0/0 (-)` | `0/2 (0%)` | `2/3 (67%)` `[E2:2,E3:1]` | `flags.csv` (`batch_checks.py`) |
| lo5 | Car | `8/29 (28%)` `[E2:8]` | `17/36 (47%)` `[E2:13,E6:8]` | `16/58 (28%)` `[E2:15,E6:2]` | `flags.csv` (`batch_checks.py`) |
| lo5 | Cyclist | `3/4 (75%)` `[E2:3]` | `9/24 (38%)` `[E2:9]` | `6/21 (29%)` `[E2:6]` | `flags.csv` (`batch_checks.py`) |
| lo5 | Pedestrian | `2/2 (100%)` `[E2:2,E3:1]` | `3/6 (50%)` `[E2:3,E3:1]` | `2/2 (100%)` `[E2:2,E3:1]` | `flags.csv` (`batch_checks.py`) |
| lo6 | Car | `29/32 (91%)` `[E2:29,E6:1]` | `32/51 (63%)` `[E2:32,E6:3]` | `32/45 (71%)` `[E2:30,E6:4]` | `flags.csv` (sau sửa `E2` giảm `91 → 35`) |
| lo6 | Cyclist | `9/9 (100%)` `[E2:9]` | `25/31 (81%)` `[E2:25]` | `6/19 (32%)` `[E2:6]` | `flags.csv` (sau sửa `E2` giảm `40 → 34`) |
| lo6 | Pedestrian | `0/0 (-)` | `2/3 (67%)` `[E2:2]` | `2/2 (100%)` `[E2:2]` | `flags.csv` (`batch_checks.py`) |

*(Lưu ý về tác động khoảng cách: ở các lô không lệch độ cao/kích thước `lo2`, `lo3`, tỷ lệ lỗi `Car` tăng rõ ở dải `30–50 m` (`lo3`: `13% → 36%`) do thưa điểm mặt đường để ước lượng `ground_z`; ngược lại ở các lô lỗi hệ thống `lo4`, `lo6`, tỷ lệ lỗi cao ngay ở tầm gần `< 15 m`: `lo4 Car` `61%`, `lo6 Car` `91%`, `lo6 Cyclist` `100%`.)*

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | `quy trình` (`L-XY`) | Toàn bộ các class (`Car`, `Cyclist`, `Pedestrian`) đều lệch tâm cùng hướng `(+0,38; -0,34 m)` so với đám mây điểm LiDAR; khi dịch `(-0,38; +0,34)` tổng số điểm trong box tăng `+51%` (`26884 → 40684`, `batch_report.json` và `audit_log.csv` `s04f15:p12`, `s03f49:p9`, `s01f29:p2`). Đây là lỗi lệch phép biến đổi tọa độ/đóng gói đầu ra trên mặt phẳng XY. |
| lo2 | `model` (`L-NONE`, chỉ có lỗi lẻ `E3/E4/E6`) | Không có sai lệch hệ thống; chỉ gặp lỗi lẻ của model/pipeline như nhận nhầm BMW X1 thành `Truck` (`s04f12:p17`, `E4`), box `Bus` bị ngắn khi bị che (`s05f28:p9`, `l=6,35 m`), và box ma trên bụi cây (`s01f05:p3`, `E6`). |
| lo3 | `model` (`L-YAW` trên `Cyclist`) | Chỉ class `Cyclist` ngược `180°`: ghép cùng vật ở frame liền kề, `Cyclist` `lo3` cùng/ngược lô khác `1/18` (các cặp không có `lo3`: `20/2`), `Car` `lo3` vẫn `26/7` như lô khác; `opp_ratio` `0,412` → `0,176` sau lật. Lỗi đúng một class, toàn lô, đúng `π` hợp với lỗi quy ước hướng đầu–đuôi của nhánh `Cyclist` (PointPillars dự đoán hướng bằng bộ phân loại hướng riêng) hơn là lỗi cảm biến (cảm biến lệch sẽ làm lệch cả `Car`). |
| lo4 | `model` (`L-SIZE` trên `Car`) | Chỉ duy nhất `135` box `Car` bị co kích thước về `~0,855×` (`3,54 × 1,49 × 1,27 m`, `0%` đạt Bảng 4.3), trong khi `Cyclist` (`1,90 × 0,68 × 1,77 m`, `96,7%` đạt Bảng 4.3) và mặt đáy vẫn bình thường (`med_dz = +0,09 m`). Chứng tỏ lỗi nằm ở tham số hậu xử lý/anchor riêng của class `Car` trong model. |
| lo5 | `model` (`L-NONE`, lỗi lẻ `E6/E8`) | `Car` và `Cyclist` khớp điểm và đúng hướng (`s01f18:p4`, `s04f58:p9`, `s04f58:p5`); chỉ gặp box ma ở dải confidence thấp (`s02f33:p18` `Pedestrian` trên kính xe `score=0,41`, `s01f18:p18` `Car` trong bụi cây) và thiếu cờ che khuất `E8` (`s01f40:p21`). |
| lo6 | `cảm biến` (`L-Z`) | Mọi class đều bay cao khỏi mặt đường đồng loạt ~`+0,52..+0,55 m` (`Car med_dz=+0,518 m`, `Cyclist +0,555 m`, `Pedestrian +0,873 m`; camera `s03f57:p1` và `s01f56:p33`), hết bay hoàn toàn sau khi dịch `--dz -0,45`. Đây là lỗi đặc trưng của sai số hiệu chỉnh độ cao gắn LiDAR / mặt đất tham chiếu. |

## 4. So với Day 24

Đối chiếu với hồ sơ Day 24 của nhóm ([member_report_v1.md](https://github.com/Dthang-zz/K5-L2-DAY24-Nhom05-CuboidChain/blob/main/ket-qua/member_report_v1.md), [audit_report_r1.json](https://github.com/Dthang-zz/K5-L2-DAY24-Nhom05-CuboidChain/blob/main/ket-qua/audit_report_r1.json), [decision.md](https://github.com/Dthang-zz/K5-L2-DAY24-Nhom05-CuboidChain/blob/main/ket-qua/decision.md)):

1. **Lỗi độ cao `E2` và kích thước `E3` (điểm yếu của người gán ở Day 24 vs lỗi hệ thống của model ở Day 25):**
   - Ở Day 24 Vòng 1, nhóm mắc **`16` lỗi `E2`** từ tác giả (riêng phần việc `L2` tới `7/65 = 1,08` lỗi `E2 / 10` hộp), còn ở Vòng 2 có **`4/7` lỗi còn sót là `E3`** (hụt nóc/độ dài trên van và SUV `#9558`, `#9661`, `#9760`), chủ yếu do lỗi thao tác lẻ từng hộp khi kéo kích thước.
   - Sang Day 25, chính hai nhóm lỗi `E2` và `E3` này xuất hiện ở quy mô **cả lô** (`lo6`: `91/128` `Car` và `40/59` `Cyclist` dính `E2`; `lo4`: `135/135` `Car` bị co khỏi Bảng 4.3), nhưng nhờ nhận ra tính lặp lại trên toàn class, nhóm xử lý dứt điểm chỉ bằng một lệnh `fix_lot.py` thay vì sửa tay từng hộp.
2. **Lỗi bỏ sót vật thật `E5`, che khuất `E8` và box ma `E6`:**
   - Điểm yếu chí mạng của nhóm ở Day 24 là **bỏ sót `E5`** (`4` ca ở Vòng 1 và `2` ca `E5` nặng `≤ 30 m` ở `s01f45` `23,0 m`, `s03f40` `25,8 m` khiến lô Day 24 bị `Rework`) cùng **`8` ca `E8`** ở Vòng 1 và `#9807` ở Vòng 2.
   - Ở Day 25 (thấy rõ từ T1 trên `s01f05` bỏ sót `Truck` `21,7 m` và `Car` `45,8 m`, và T4 `s01f40:p21`, `s05f41:p22` `occluded=0`), model pre-label cũng yếu hệt như vậy ở các vật bị che khuất (`E5`, `E8`). Ngược lại, **khác biệt lớn nhất** là model sinh rất nhiều **box ma `E6`** (`13/40` lượt soi trong `audit_log.csv`) ở bụi cây/cột/kính xe khi `score < 0,45` hoặc không có `score`, trong khi con người ở Day 24 hầu như không tạo box ma (`3` ca ở Vòng 1 và `0` ca ở Vòng 2).
3. **Lỗi ngược đầu `E1` (`180°`):**
   - Ở Day 24 Vòng 1 có `6` ca `E1` do người gán và pre-label trên một số xe riêng lẻ (cùng `3` xe ngược đầu `180°` ở T1 `s01f05` `p3, p6, p10`); sang Day 25 lỗi này xuất hiện ở quy mô **cả lô**: toàn bộ `Cyclist` của `lo3` ngược `180°`. Nhóm suýt bỏ sót vì soi camera từng box dễ đọc nhầm đầu–đuôi xe đạp (giống điểm yếu `E1` ở Day 24); so cùng vật giữa các lô bằng số mới bắt được.

## 5. Chưa xem

- **Dải khoảng cách xa `30–50 m` và lỗi bỏ sót `E5`:** `40` lượt mở box ở T4 tập trung chủ yếu ở dải `8–33 m` để nhìn rõ cụm điểm và camera; nhóm chưa quét kiểm diện rộng dải `30–50 m` (nơi `E2` và `E6` có tỷ lệ cờ cao ở `lo1, lo3, lo5`) và chưa rà soát lỗi bỏ sót vật thật `E5` trên 36 frame của 6 lô (các lỗi này cần được bổ sung kiểm tra trong mẫu QC ngẫu nhiên `60` box ở T6).
- **Các class ít mẫu:** Trong 40 lượt T4, nhóm mới xem `1/2` `Bus` và `1/8` `Truck` ở `lo2`, `1/10` `Pedestrian` ở `lo5`, chưa mở kiểm tra riêng `Pedestrian` ở `lo1, lo2, lo3, lo4, lo6`.
- **Các biến thể `lo1_fixed.json`, `lo4_fixed.json`, `lo6_fixed.json` chưa xóa từng box ma `E6` cá biệt** (như các box cây bụi đã phát hiện ở `s01f59:p1`, `s05f39:p24`, `s01f59:p32`, `s02f06:p25`, `s02f34:p8`, `s01f43:p22`, `s03f57:p23`) vì T4 ưu tiên sửa biến đổi cả lô và giữ nguyên `box_id` ổn định trước khi rút mẫu QC ở T6; các lỗi lẻ này được lập phiếu gửi đội model.
