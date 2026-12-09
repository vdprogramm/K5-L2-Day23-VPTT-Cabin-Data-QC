# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nhóm VPTT (Nguyễn Khánh Tùng tổng hợp; Đinh Thành Vinh, Võ Tiến Phát, Phạm Đức Thọ đồng kiểm) · Ngày: 2026-12-09 · Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
Script `src/kiem_cabin.py` thực thi đầy đủ các kiểm tra cơ bản (đã sửa `hoso_danh_tinh_co_ban` để không báo nhầm `"GPS tắt"` và thay `hoso_thieu_phieu_co_ban` bằng `todo1_hoso_phieu`), **TODO-1…7** bắt buộc và **4 nhóm quy tắc nâng cao** (`tuychon_danh_tinh_nang_cao`, `tuychon_dms_mar_kich_ban`, `tuychon_oms_nang_cao`, `tuychon_bai3_vi_tri`). Trên lô luyện `luyen/CAB-L01`, script đạt **100,0% recall (26/26)** và **96,3% precision** ở phần bắt buộc (**40/40 điểm**) cùng **100,0% recall (5/5)** ở phần điểm cộng.

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest / 56 phiếu / 354 dòng chia tập / 15 ô ma trận | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame / 11 sự kiện | 22 | 15 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn COCO / 1.632 dòng pose | 22 | 11 |
| **Tổng cộng (`ket-qua/report_CAB-B01.csv`)** | — | **73** | **52** |

## 2. Người xem gì
- **Đã mở ảnh/video và bảng hồ sơ xác nhận**: tổng cộng **50 cờ** trong `ket-qua/issue_list.csv` (`I-001`..`I-050`), trong đó:
  - **34 cờ OMS/DMS** mở ảnh trực quan qua `src/xem.py` (gồm toàn bộ **11/11 cờ OMS mức `cao`**, 9 cờ OMS mức `tb`/`thap`, và 14 cờ DMS/Bài 3 kèm biểu đồ EAR/MAR lưu tại `ket-qua/issue/`): phát hiện **28 lỗi thật**, **6 ca hợp lệ** (`precision` phần mở ảnh = **82,4%**).
  - **16 cờ còn lại** (3 cờ DMS cấp bảng/CSV như `end_nho_hon_start`, `su_kien_qua_ngan`, `thieu_skeleton` và **13 cờ Hồ sơ** đại diện toàn bộ các mã lỗi của 29 cờ `hoso`) đối chiếu trực tiếp trên CSV nguồn: cả **16/16 đều là lỗi thật**.
  - **Tổng hợp trên 50 cờ đã xác nhận**: **44 lỗi thật**, **6 hợp lệ** -> **precision ước lượng = 88,0%**.
- **Mẫu kiểm tay ngoài cờ (mục KHÔNG bị script gắn cờ)**:
  - **10 ảnh OMS không bị cờ**: mở xem ảnh trực tiếp 5 ảnh (`oms_4, 14, 25, 29, 34`) và rà nhãn/pose 5 ảnh (`20, 22, 24, 30, 32`) -> **0 lỗi** (xác nhận các ca khó hợp lệ: `oms_24` khoanh tay, `oms_29` gắn đúng `UNCERTAIN_SCOPE`, `oms_32` trẻ bật `can_review=true`, `oms_34` che chân nhưng thấy dây `fastened`).
  - **Hồ sơ & DMS ngoài cờ**: rà `cab_2019.mp4` (`"GPS tắt khi thu"` — hợp lệ), 54 dòng `source=synth` không `consent_id` (hợp lệ), `cab_1003` đoạn đeo kính không tụt EAR nền (hợp lệ) -> **0 lỗi** -> **ước lượng lỗi lọt trên mẫu kiểm ≈ 0% (0/10 ảnh OMS & 0 ca hồ sơ đối chứng)**.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được**:
  - **Box lỏng/lệch vừa hoặc mất neo hoàn toàn**: script không kiểm IoU hình học của bounding box `person`/`face` so với ranh giới cơ thể; nếu cả box lẫn nhãn liên quan cùng bị bỏ sót (không có `child_seat` hoặc không có `person`), script không phát hiện được.
  - **Nhầm `mouth=talk` với `closed` hoặc sai `gaze` tinh tế** (`road` vs `mirror`/`cluster`): chỉ kiểm tra được khi mở video kết hợp bối cảnh tay lái/màn hình vì `head`/`gaze` không có công thức góc 3D tuyệt đối trong script.
  - **Chất lượng đa giác dây chéo sát biên vai/ngực**: script chỉ kiểm điểm cổ tay 10–11 có rơi vào mặt nạ hay không; nếu mặt nạ cắt lệch vài pixel sang áo hoặc không phủ hết dải dây trên ngực, chỉ mắt người mới thấy.
- **Quy tắc còn báo nhầm nhiều / là cờ ứng viên (và cách xử lý)**:
  - `ghe_tre_khong_tre` (mức `thap`, 6 cờ trên `CAB-B01`): không phân biệt được ghế trẻ em trống thật với ghế có trẻ bị sót nhãn `person`. Khi kiểm ảnh thật (`I-016`..`I-020`), **4/6 ca là ghế trống hợp lệ** (`oms_10, 18, 37, 39`), **1 ca là trẻ ngồi ở `S4` bị gắn nhầm `seat=S5`** (`oms_15`), và **1 ca là lỗi sót nhãn trẻ cực kỳ quan trọng tại `oms_36` (`#237`)**. Vì vậy giữ mức `thap` làm hàng chờ bắt buộc mở ảnh.
  - `thu_tu_doc` (mức `thap`, 1 cờ ở `cab_1006` `122-188`): ở góc camera táp-lô khi tài xế ngửa đầu (`head=up`, kịch bản `DMS-06`), thứ tự dọc mắt/mũi đảo một phần là **hợp lệ** (`I-034`); chỉ giữ mức `thap` để đối chứng góc quay.
  - `thieu_mat_na` khi sai `seat` (`I-012` ở `oms_38`): do `#246` ngồi ở `S3` (đã có mặt nạ `#247`) nhưng gắn nhầm `seat=S4`, dẫn tới `thieu_mat_na` ở `S4` chỉ là cờ hệ quả; khắc phục bằng cách luôn ưu tiên sửa `seat_theo_hong` (`I-013`) trước khi vẽ thêm mặt nạ.

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định**: **HOLD — Yêu cầu REWORK toàn diện trước khi Release** (tuyệt đối **KHÔNG Release** ở trạng thái hiện tại).
- **Lý do (dẫn mã issue)**:
  1. **Vi phạm pháp lý & ẩn danh dữ liệu (`hoso`, mức chặn cứng)**:
     - **5 clip thuộc phiếu `C021` (`P021`) đã rút đồng ý** (`trang_thai=da_rut`) vẫn còn trong manifest (`I-044`).
     - **12 dòng dữ liệu thật khác chưa đủ điều kiện pháp lý**: 2 clip thiếu `consent_id` (`I-043`), 4 clip `C045` do nhân viên tick hộ (`I-045`), 5 clip `C026` thiếu mục `rut_lai` (`I-046`), 1 clip `cab_2094.mp4` gắn sai phiếu `C001` của `P001` cho `P002` (`I-047`).
     - **5 trường hợp lộ PII/vị trí/biển số**: tên thật `Nguyen_Van_An` (`I-038`) và `tran.thi.binh` (`I-039`), tọa độ GPS/lat-lon (`I-040`, `I-041`), biển số `30A-512.34` (`I-042`).
  2. **Rò rỉ chia tập & thiếu hụt ma trận phủ (`hoso`)**: 3 ảnh `syn_0001..0003.png` nằm trong `test` và `P002` xuất hiện ở cả `train` và `test` (`I-048`, `I-049`); 3 ô nhóm đeo khẩu trang thiếu so với mục tiêu 10 clip thật, trong đó `khau_trang|nang_gat` bằng `0/10` (`I-050`).
  3. **Lỗi nhãn DMS/Bài 3 và OMS mức `cao` ảnh hưởng trực tiếp huấn luyện**:
     - DMS/Bài 3: lệch sự kiện ngáp (`I-021`, `I-022`), thiếu sự kiện nhắm mắt (`I-027`), nhãn `eye=open` khi mắt nhắm kín (`I-028`), bỏ sót ngáp ~48 frame ở `cab_1008` (`I-037`), đảo trái/phải (`I-025`), thiếu skeleton (`I-032`), lặp `point_id` (`I-031`), điểm ngoài hộp (`I-035`), nhảy điểm (`I-023`), lóa kính (`I-026`), `gaze` trống (`I-029`), sự kiện đảo/chồng/quá ngắn (`I-024, I-030, I-036`).
     - OMS/Bài 1, 2, 4: trẻ ở ghế lái (`I-003`), trùng ghế/sai `seat` theo hông (`I-001, I-002, I-005, I-013`), thiếu `belt` (`I-004`), đoán `belt=fastened` khi che ngực (`I-015`), sót nhãn trẻ trong `child_seat` (`I-016`), thiếu/trùng/phủ tay mặt nạ dây (`I-006, I-007, I-008`), thiếu pose / đảo pose L-R / `occ+out` / thiếu `UNCERTAIN_SCOPE` (`I-009, I-010, I-011, I-014`).
- **Việc phải xong trước khi gửi khách**:
  1. **Xóa cứng** 5 clip và toàn bộ nhãn liên quan tới `C021/P021` (`da_rut`); tách **tạm giữ** 12 clip (`C045`, `C026`, `cab_2033`, `cab_2275`, `cab_2094`) cho tới khi có phiếu hợp lệ do người tham gia tự tick đúng người (`I-043`..`I-047`).
  2. **Ẩn danh hóa** tên file và xóa sạch tọa độ GPS, biển số khỏi `manifest.csv`; cập nhật đồng bộ `chia_tap.csv` (`I-038`..`I-042`).
  3. **Sửa chia tập**: chuyển `syn_0001..0003.png` về `train`, gom toàn bộ clip của `P002` về một tập duy nhất (`I-048`, `I-049`), và lập kế hoạch thu bổ sung ít nhất 15 clip thật cho 3 ô `khau_trang` (`I-050`).
  4. **Rework nhãn DMS & OMS** theo danh sách `I-001`..`I-037`, sau đó chạy lại `src/kiem_cabin.py` đảm bảo **0 cờ mức `cao`** còn lỗi thật mới được duyệt `Release`.
