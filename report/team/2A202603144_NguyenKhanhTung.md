# Báo cáo cá nhân · Day 23

- MSSV: `2A202603144`
- Họ và tên: Nguyễn Khánh Tùng
- Tên nhóm: VPTT

## Phần việc và bằng chứng

- **Thực hiện TODO-1, TODO-2 và Danh tính nâng cao (`src/kiem_cabin.py`)**:
  - TODO-1 (`todo1_hoso_phieu`): chỉ kiểm phiếu cho `source=real` (tránh bẫy 54 dòng synthetic không `consent_id`), phát hiện đầy đủ trên `CAB-B01`: **2 clip thiếu mã phiếu** (`thieu_phieu`: `cab_2033.mp4`, `cab_2275.mp4`), **1 clip gắn sai người** (`phieu_sai_nguoi`: `cab_2094.mp4` gắn `C001` của `P001` cho `P002`), và **14 clip phiếu không hợp lệ** (`phieu_khong_hop_le`: 5 clip `C021` `da_rut`, 4 clip `C045` `nguoi_tick=nhan_vien`, 5 clip `C026` thiếu mục `rut_lai`).
  - TODO-2 (`todo2_hoso_chia_tap_ma_tran`): bắt **3 ảnh synthetic ở `test`** (`syn_0001..0003.png`, `synth_trong_test`), **1 người rò rỉ train/test** (`P002`: `cab_2074.mp4` ở `train` và 5 clip `cab_2094, 2177, 2239, 2259, 2280.mp4` ở `test`, `ro_ri_nguoi`), và **3 ô ma trận phủ thiếu** (`khau_trang|dem_ir=7/10`, `khau_trang|nang_gat=0/10`, `khau_trang|ham=8/10`, `o_thieu`).
  - Danh tính nâng cao (`tuychon_danh_tinh_nang_cao`): bắt thêm `tran.thi.binh_dms03.mp4` (`danh_tinh_ten_nang_cao`), tọa độ ẩn `21.0131, 105.7768` (`danh_tinh_gps_nang_cao`), biển số `30A-512.34` (`danh_tinh_bien_so`), đồng thời loại trừ an toàn bẫy `"GPS tắt khi thu"` (`cab_2019.mp4`).
- **Kiểm chéo, sửa lỗi script & chuẩn hóa bằng chứng QA**:
  - Phát hiện và sửa 2 cờ nhầm ở phần bắt buộc (`thieu_mat_na` khi sai `seat` theo hông và `su_kien_vs_frame` trùng lặp trên đoạn chồng lấn ở `cab_1007`) cùng 3 cờ nhầm hệ quả ở OMS nâng cao, đưa `CAB-L01` lên **100,0% recall / 100,0% precision (40/40 điểm)**.
  - Chỉnh lại bằng chứng sai thực tế của `P002` trong `ket-qua/issue_list.csv` (`I-047`), bổ sung 6 unit test kiểm chứng quy tắc vào `tests/test_qc.py` khớp kết quả thực tế của `ket-qua/prompt_ai.md`, và hoàn thiện bảng tổng hợp 4 nhóm điểm cộng (bằng chứng lỗi, mẫu đối chứng hợp lệ, giới hạn) trong `report/team/group_report.md` với **68 cờ (`50` mức cao)** và quyết định **Hold / Rework** dẫn `I-001`..`I-048`.

## Điều rút ra

Hai bài học trọng tâm từ khâu dữ liệu hồ sơ và rà soát chéo toàn bài:
1. **Không tin cờ hoặc con số tóm tắt khi chưa đối chiếu bảng nguồn**: nếu chỉ kiểm cột `consent_id` có trống hay không sẽ bỏ lọt 14 clip đã điền mã phiếu nhưng vô hiệu (`C021` `da_rut`, `C045` `nguoi_tick=nhan_vien`, `C026` `rut_lai=0`); tương tự, khi kiểm chéo `issue_list.csv` phải đối chiếu ngược với `chia_tap.csv` để tránh ghi nhầm tên tệp minh họa.
2. **Tách biệt nguyên nhân gốc và cờ hệ quả trong script QC**: sửa trực tiếp `todo6_bai2_mat_na` theo vị trí hông `_ghe_theo_hong()` và lọc sự kiện chồng lấn ở `todo3_dms_su_kien_vs_frame` giúp loại bỏ cờ nhầm bắt buộc mà không đánh mất bất kỳ lỗi thật nào.
