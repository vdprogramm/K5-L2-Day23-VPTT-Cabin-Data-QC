# Báo cáo cá nhân · Day 23

- MSSV: `2A202603144`
- Họ và tên: Nguyễn Khánh Tùng
- Tên nhóm: VPTT

## Phần việc và bằng chứng

- **Thực hiện TODO-1, TODO-2 và Danh tính nâng cao (`src/kiem_cabin.py`)**:
  - TODO-1 (`todo1_hoso_phieu`): chỉ kiểm phiếu cho `source=real` (tránh bẫy 54 dòng synthetic không `consent_id`), phát hiện đầy đủ trên `CAB-B01`: **2 clip thiếu mã phiếu** (`thieu_phieu`: `cab_2033.mp4`, `cab_2275.mp4`), **1 clip gắn sai người** (`phieu_sai_nguoi`: `cab_2094.mp4` gắn `C001` của `P001` cho `P002`), và **14 clip phiếu không hợp lệ** (`phieu_khong_hop_le`: 5 clip `C021` `da_rut`, 4 clip `C045` `nguoi_tick=nhan_vien`, 5 clip `C026` thiếu mục `rut_lai`).
  - TODO-2 (`todo2_hoso_chia_tap_ma_tran`): bắt **3 ảnh synthetic ở `test`** (`syn_0001..0003.png`, `synth_trong_test`), **1 người rò rỉ train/test** (`P002`, `ro_ri_nguoi`), và **3 ô ma trận phủ thiếu** (`khau_trang|dem_ir=7/10`, `khau_trang|nang_gat=0/10`, `khau_trang|ham=8/10`, `o_thieu`).
  - Danh tính nâng cao (`tuychon_danh_tinh_nang_cao`): bắt thêm `tran.thi.binh_dms03.mp4` (`danh_tinh_ten_nang_cao`), tọa độ ẩn `21.0131, 105.7768` (`danh_tinh_gps_nang_cao`), biển số `30A-512.34` (`danh_tinh_bien_so`), đồng thời loại trừ an toàn bẫy `"GPS tắt khi thu"` (`cab_2019.mp4`).
- **Tổng hợp Ô 4 và quyết định lô (`report/team/group_report.md`)**: đối khớp số liệu 73 cờ (`52` mức `cao`) trên `CAB-B01`, dẫn chiếu `I-038`..`I-050` trong `ket-qua/issue_list.csv` để chốt quyết định **Hold / Rework**.

## Điều rút ra

Một lỗi cực kỳ dễ bỏ lọt nếu dùng kiểm tra đơn giản (như bản `hoso_thieu_phieu_co_ban` chỉ kiểm cột `consent_id` có trống hay không) là các clip **đã điền đủ `consent_id` nhưng phiếu vô hiệu**:
- Phiếu `C021` trong `phieu_dong_y.csv` có đủ 6 ô tick nhưng `trang_thai=da_rut` (5 clip của `P021`, `I-044`);
- Phiếu `C045` có `trang_thai=hieu_luc` nhưng `nguoi_tick=nhan_vien` thay vì `nguoi_tham_gia` (4 clip của `P045`, `I-045`);
- Phiếu `C026` thiếu đúng 1 ô `rut_lai=0` (`I-046`).
Do đó bắt buộc phải join ba bảng `manifest.csv × phieu_dong_y.csv × nguoi_tham_gia.csv` và kiểm đủ cả `person_id`, `trang_thai`, `nguoi_tick` và đủ 6 điều khoản đồng ý; khi phát hiện `da_rut` phải ưu tiên **xóa cứng dữ liệu và báo team model** trước khi làm các bước QC tiếp theo.
