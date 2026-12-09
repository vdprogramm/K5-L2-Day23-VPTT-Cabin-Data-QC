# Báo cáo cá nhân · Day 23

- MSSV: `2A202603130`
- Họ và tên: Võ Tiến Phát
- Tên nhóm: VPTT

## Phần việc và bằng chứng

- **Thực hiện & tối ưu TODO-6, TODO-7 và OMS nâng cao (`src/kiem_cabin.py`)**:
  - Tách các hàm dùng chung `_pose_visible()` và `_ve_mat_na_polygon()` cho nhóm kiểm tra OMS, đồng thời đóng tài nguyên JSON an toàn (`with open`) trong `nap_lo()` để loại bỏ toàn bộ `ResourceWarning` khi chạy kiểm thử.
  - TODO-6 (`todo6_bai2_mat_na`): rasterize đa giác `seatbelt` bằng `PIL` + `numpy`, phát hiện `thieu_mat_na` (tránh lặp khi cả hai vai bị che và tránh cờ hệ quả khi người ngồi bị gán nhầm `seat` nhưng ghế thật theo hông đã có mặt nạ `diagonal`), `mat_na_trung` (>30% diện tích nhỏ hơn), và `mat_na_phu_tay` (cổ tay 10/11 Visible rơi vào mặt nạ dây chéo).
  - TODO-7 (`todo7_bai4_pose`): phát hiện `thieu_pose`, `pose_occ_out`, `pose_thieu_scope` (`<6` điểm Visible còn mốc đầu nhưng thiếu `UNCERTAIN_SCOPE`), và `pose_dao_lr` (chỉ kiểm vai 6–7 và hông 12–13, giữ nguyên ngoại lệ khoanh tay).
  - OMS nâng cao (`tuychon_oms_nang_cao`): kiểm tra `seat_theo_hong` dựa trên `so_do_ghe.json`, `belt_khong_can_cu`, `ghe_tre_lech`, và cờ ứng viên mức thấp `ghe_tre_khong_tre` (chỉ cờ khi `child_seat` không có box `person` nào nằm bên trong).
- **Kiểm ảnh xác nhận toàn bộ cờ OMS (`ket-qua/issue_list.csv`, `I-001`..`I-018`)**: chạy `src/xem.py oms` và mở xem trực tiếp **toàn bộ 18 cờ OMS** (gồm **10/10 cờ OMS mức `cao`** và **8 cờ OMS mức `tb`/`thap`**, kết luận **14 lỗi thật** và **4 ca hợp lệ**, lưu tại `ket-qua/issue/oms_*.png`), đồng thời rà 10 ảnh OMS không bị cờ (`oms_4, 7, 14, 25, 34` và `20, 22, 24, 29, 30`).
- **Kiểm thử tự động phần OMS & soát toàn vẹn hồ sơ (`tests/test_qc.py`)**: bổ sung 3 bộ unit test cho `todo6_bai2_mat_na` (`mat_na_trung`, `mat_na_phu_tay`), `todo7_bai4_pose` (`thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr`, ngoại lệ khoanh tay) và kiểm tra tự động độ phủ 100% cờ OMS mức `cao` + tệp ảnh trong `ket-qua/issue_list.csv` (tổng **17/17 test pass** không còn cảnh báo); sửa 2 đường dẫn tương đối lỗi trong `ket-qua/prompt_ai.md`.

## Điều rút ra

Qua mở ảnh kiểm chứng **5 cờ `ghe_tre_khong_tre`** (mức `thap`) và **ảnh `oms_38` (`I-011`)**, bài học rõ nhất là không bao giờ kết luận máy móc trước khi nhìn ảnh:
- 4 ảnh (`oms_10`, `oms_18`, `oms_37`, `oms_39` — `I-015`..`I-018`) là **ghế trẻ em trống thật** (`hop_le`).
- Đặc biệt tại **`oms_36` (`#237`, `I-014`)**, ảnh cho thấy **có em bé ngồi rõ ràng trong ghế trẻ em `S3` nhưng bị bỏ sót hoàn toàn box `person` và `pose`**. Nếu bỏ qua cờ ứng viên mức `thap` này, lỗi sót nhãn trẻ (nhóm đối tượng an toàn ưu tiên cao trong cabin) sẽ lọt qua khâu QC.
- Ngoài ra, ở `oms_38` (`I-011`), việc đối chiếu ảnh cùng vị trí hông 12–13 cho thấy `#246` ngồi ở `S3` (đã có mặt nạ `#247`) nhưng bị gán nhầm `seat=S4`; nhờ vậy nhóm bổ sung kiểm tra theo hông trong `todo6_bai2_mat_na` để triệt tiêu cờ nhầm hệ quả `thieu_mat_na` trên cả lô luyện (`oms_3` ảnh `#19`) lẫn lô chấm (`oms_38` ảnh `#246`).
