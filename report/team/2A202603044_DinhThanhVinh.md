# Báo cáo cá nhân · Day 23

- MSSV: `2A202603044`
- Họ và tên: Đinh Thành Vinh
- Tên nhóm: VPTT

## Phần việc và bằng chứng

- **Setup & tích hợp `src/kiem_cabin.py`**: khởi tạo luồng chạy chuẩn trên `luyen/CAB-L01` và `lo/CAB-B01`, bỏ `hoso_thieu_phieu_co_ban` trong `main()`, hiệu chỉnh `hoso_danh_tinh_co_ban` để không báo nhầm `"GPS tắt"` (`CAB-L01-032`). Sau khi đồng kiểm cùng nhóm để loại cờ hệ quả `su_kien_vs_frame` trên sự kiện chồng lấn ở `cab_1007`, kết quả chạy `src/cham_report.py` trên lô luyện đạt **100,0% recall (26/26)**, **100,0% precision (26/26)** ở phần bắt buộc (**40/40 điểm**) và **100,0% recall (5/5)** ở phần điểm cộng.
- **Thực hiện TODO-3, TODO-4 và TODO-5 (DMS & Bài 3)**:
  - TODO-3: kiểm nhãn ngoài `GIA_TRI` (`gia_tri_khong_hop_le`), sự kiện cùng loại chồng lấn (`chong_lan`), và đối chiếu 2 chiều `events.csv` ↔ `frames.csv` (`su_kien_vs_frame`, `frame_thieu_su_kien`).
  - TODO-4: tính EAR 6 điểm theo từng mắt và ngưỡng động `45% * median(EAR lúc eye=open của chính clip)` (`ear_vs_nhan`), gộp khoảng trùng giữa hai mắt.
  - TODO-5: kiểm trùng `point_id` trong group (`trung_point_id`), thiếu skeleton (`thieu_skeleton`), `occluded=1` + `outside=1` (`occ_va_out`), và đảo trái/phải theo ảnh (`dao_trai_phai`).
- **Quy tắc nhờ AI (`ket-qua/prompt_ai.md`)**: viết prompt 4 phần cho `ear_vs_nhan`, sửa các lỗi bản AI sinh (ngưỡng cứng `0.2`, thiếu lọc `outside=="0"`, nhân đôi cờ 2 mắt) và kiểm chứng tự động trong `tests/test_qc.py` đạt **5/5 cờ** trên bộ sai cố ý, **0/5 cờ** trên bộ đúng.
- **Đối chiếu issue**: phụ trách xác nhận nhóm cờ DMS trong `ket-qua/issue_list.csv` (`I-019, I-020, I-022..I-026, I-029..I-031, I-034`) kèm ảnh bằng chứng `cab_1001_ear.png`, `cab_1002_f45.png`, `cab_1003_f162.png`, `cab_1004_f100.png`, `cab_1005_f204.png`, `cab_1006_f225.png`, `cab_1007_f170.png`.
- **Soát fork & nghiệm thu cuối**: kiểm tra toàn bộ hồ sơ nộp trên nhánh `main` sau hợp nhất nhóm, chạy lại `python -m unittest discover -s tests` (17/17 PASS) và đối chiếu tái tạo `ket-qua/report_CAB-B01.csv` (68 cờ, sai lệch `(0, 0)`).

## Điều rút ra

Ca **cần mở video/ảnh để xác nhận** điển hình nhất là quy tắc `ear_vs_nhan` trên hai clip `cab_1003` (`154-171`, `I-024`) và `cab_1004` (`92-109`, `I-026`):
- Cùng một cờ `ear_vs_nhan`, nhưng khi mở `cab_1003_f162.png`, mắt trái tài xế đeo kính vẫn **mở rõ**, chỉ có vệt lóa trắng trên tròng kính làm sụp các điểm `mattrai` (14–21) — kết luận là lỗi tọa độ Bài 3 (`diem_mat_sai_loa`), **không sửa `eye=open`**.
- Ngược lại, ở `cab_1004_f100.png`, cả hai mắt **nhắm kín** nhưng `frames.csv` lại ghi `eye=open` — kết luận là lỗi nhãn trạng thái mắt (`nhan_mat_sai`), cần sửa `eye=closed`.
Nếu chỉ dựa vào cờ tự động hoặc dùng ngưỡng EAR cố định `0,2` (với người đeo kính như `cab_1003` có EAR mở tự nhiên chỉ ~`0,21`), script sẽ vừa báo nhầm hàng loạt vừa gợi ý sửa nhầm chỗ.
