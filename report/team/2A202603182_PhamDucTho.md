# Báo cáo cá nhân · Day 23

- MSSV: `2A202603182`
- Họ và tên: Phạm Đức Thọ
- Tên nhóm: VPTT

## Phần việc và bằng chứng

- **Thực hiện quy tắc nâng cao DMS (`tuychon_dms_mar_kich_ban`, `tuychon_bai3_vi_tri` trong `src/kiem_cabin.py`)**:
  - `mar_vs_nhan`: tính MAR môi trong (`42/46`, `44/48`), hiệu chỉnh ngưỡng `MAR > 0.65` liên tục `>= 10` frame khi `mouth != yawn` để bắt ca ngáp bỏ sót mà không báo nhầm nói chuyện (`talk` có MAR tối đa ~`0.295` trên `cab_1005`). Trên `CAB-B01`, phát hiện chính xác `cab_1008` đoạn `126-173` (`I-035`).
  - `lech_kich_ban`: đối chiếu `kich_ban.csv` với `events.csv`, phát hiện lệch số sự kiện tại `cab_1003`, `cab_1005`, `cab_1007`.
  - Vị trí Bài 3: phát hiện `diem_ngoai_hop` (`cab_1007` f90 điểm 11, `I-033`), `nhay_diem` (`cab_1001` f180-181 nhóm môi ngoài, `I-021` — đã lọc frame đổi đảo L/R hoặc điểm ngoài hộp để tránh trùng), và cờ ứng viên mức thấp `thu_tu_doc` (`cab_1006` f122-188, `I-032`).
- **Kiểm mẫu ngoài cờ & hoàn thiện `ket-qua/issue_list.csv`**: mở ảnh bằng chứng `cab_1001_f180.png`, `cab_1004_f302.png`, `cab_1006_f150.png`, `cab_1007_f90.png`, `cab_1008_f150.png`, đồng kiểm mẫu không cờ cùng nhóm và chuẩn hóa bảng 48 dòng `ket-qua/issue_list.csv` (`I-001`..`I-048`) khớp 1-1 với `ket-qua/report_CAB-B01.csv`.
- **Kiểm chéo & xác nhận tái tạo cuối**: đối chiếu phần việc của Nguyễn Khánh Tùng (TODO-1/2 hồ sơ & Ô 4 `report/team/group_report.md`), chạy lại `src/kiem_cabin.py` trên `CAB-L01` (bắt buộc **100,0% precision / 100,0% recall**, 40/40 điểm; điểm cộng 5/5), tái tạo khớp **68/68 cờ** `ket-qua/report_CAB-B01.csv` và chạy `python -m unittest tests/test_qc.py` (**17/17 PASS**).

## Điều rút ra

Hai tình huống đối nghịch cho thấy ranh giới giữa **lỗi lọt nếu thiếu quy tắc nâng cao** và **cờ nhầm nếu thiếu kiểm tra ngữ cảnh**:
1. **Lỗi dễ bỏ lọt (`cab_1008`, `I-035`)**: cả `frames.csv` (`mouth=closed/talk`) và `events.csv` (chỉ có 2 sự kiện `phone`, đúng với kịch bản `DMS-08`) đều **không có mâu thuẫn nội bộ**, nên các kiểm tra bắt buộc hoàn toàn không phát hiện ra đoạn ngáp 48 frame (`126-173`, `MAR ~ 1.0`, miệng mở tròn rõ trên `cab_1008_f150.png`). Chỉ khi kết hợp hình học `MAR` từ Bài 3 mới bắt được lỗi `ngap_bo_sot` này.
2. **Ca hợp lệ cần giữ nguyên (`cab_1006`, `I-032`)**: cờ `thu_tu_doc` báo đảo thứ tự dọc mắt/mũi đoạn `122-188`, nhưng khi đối chiếu kịch bản `DMS-06` và mở `cab_1006_f150.png` thấy tài xế ngửa đầu nhìn trần (`head=up`) với camera táp-lô thấp — đây là hiện tượng phối cảnh **hợp lệ**, không được sửa tọa độ mắt/mũi.
