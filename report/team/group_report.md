# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nhóm VPTT (Nguyễn Khánh Tùng tổng hợp; Đinh Thành Vinh, Võ Tiến Phát, Phạm Đức Thọ đồng kiểm) · Ngày: 2026-12-09 · Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
Script `src/kiem_cabin.py` thực thi đầy đủ các kiểm tra cơ bản (đã sửa `hoso_danh_tinh_co_ban` để không báo nhầm `"GPS tắt"` và thay `hoso_thieu_phieu_co_ban` bằng `todo1_hoso_phieu`), **TODO-1…7** bắt buộc (đã lọc cờ hệ quả `thieu_mat_na` khi sai `seat` theo hông và `su_kien_vs_frame` trùng lặp trên đoạn chồng lấn), cùng **4 nhóm quy tắc nâng cao** (`tuychon_danh_tinh_nang_cao`, `tuychon_dms_mar_kich_ban`, `tuychon_oms_nang_cao`, `tuychon_bai3_vi_tri`). Trên lô luyện `luyen/CAB-L01`, script đạt **100,0% recall (26/26)** và **100,0% precision (26/26)** ở phần bắt buộc (**40/40 điểm**) cùng **100,0% recall (5/5)** ở phần điểm cộng.

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest / 56 phiếu / 354 dòng chia tập / 15 ô ma trận | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame / 11 sự kiện | 21 | 14 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn COCO / 1.632 dòng pose | 18 | 10 |
| **Tổng cộng (`ket-qua/report_CAB-B01.csv`)** | — | **68** | **50** |

## 2. Người xem gì
- **Đã mở ảnh/video và bảng hồ sơ xác nhận**: tổng cộng **48 cờ** trong `ket-qua/issue_list.csv` (`I-001`..`I-048`), trong đó:
  - **32 cờ OMS/DMS** mở ảnh trực quan qua `src/xem.py` (gồm toàn bộ **10/10 cờ OMS mức `cao`**, 8 cờ OMS mức `tb`/`thap`, và 14 cờ DMS/Bài 3 kèm biểu đồ EAR/MAR lưu tại `ket-qua/issue/`): phát hiện **27 lỗi thật**, **5 ca hợp lệ** (`precision` phần mở ảnh = **84,4%**).
  - **16 cờ còn lại** (3 cờ DMS cấp bảng/CSV `I-022`, `I-028`, `I-030` và **13 cờ Hồ sơ** `I-036`..`I-048` đại diện toàn bộ các mã lỗi của 29 cờ `hoso`) đối chiếu trực tiếp trên CSV nguồn: cả **16/16 đều là lỗi thật**.
  - **Tổng hợp trên 48 cờ đã xác nhận**: **43 lỗi thật**, **5 hợp lệ** -> **precision ước lượng = 89,6%**.
- **Mẫu kiểm tay ngoài cờ (mục KHÔNG bị script gắn cờ)**:
  - **10/40 ảnh OMS không bị cờ (25% lô)**, chọn phân tầng theo các tình huống bẫy khó: mở xem ảnh trực tiếp 5 ảnh (`oms_4, 7, 14, 25, 34` — kiểm bẫy người lớn bế trẻ `oms_7`, trẻ trong ghế trẻ em hợp lệ `oms_14, 25`, che chân thấy dây `oms_34`) và rà nhãn/pose 5 ảnh (`oms_20, 22, 24, 29, 30` — kiểm khoanh tay `oms_24`, gắn đúng `UNCERTAIN_SCOPE` `oms_29`) -> **0 lỗi**.
  - **Hồ sơ & DMS ngoài cờ**: rà `cab_2019.mp4` (`"GPS tắt khi thu"` — hợp lệ), 54 dòng `source=synth` không `consent_id` (hợp lệ), `cab_1003` đoạn đeo kính không tụt EAR nền (hợp lệ), `cab_1007` khẩu trang `mouth=occluded` và môi `outside=1` (hợp lệ) -> **0 lỗi** -> **ước lượng lỗi lọt trên mẫu kiểm ≈ 0% (0/10 ảnh OMS & 0 ca hồ sơ/DMS đối chứng)**.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được**:
  - **Box lỏng/lệch vừa hoặc mất neo hoàn toàn**: script không kiểm IoU hình học của bounding box `person`/`face` so với ranh giới cơ thể; nếu cả box lẫn nhãn liên quan cùng bị bỏ sót (không có `child_seat` hoặc không có `person`), script không phát hiện được.
  - **Nhầm `mouth=talk` với `closed` hoặc sai `gaze` tinh tế** (`road` vs `mirror`/`cluster`): chỉ kiểm tra được khi mở video kết hợp bối cảnh tay lái/màn hình vì `head`/`gaze` không có công thức góc 3D tuyệt đối trong script.
  - **Chất lượng đa giác dây chéo sát biên vai/ngực**: script chỉ kiểm điểm cổ tay 10–11 có rơi vào mặt nạ hay không; nếu mặt nạ cắt lệch vài pixel sang áo hoặc không phủ hết dải dây trên ngực, chỉ mắt người mới thấy.
- **Quy tắc còn báo nhầm / là cờ ứng viên (và cách xử lý)**:
  - `ghe_tre_khong_tre` (mức `thap`, 5 cờ trên `CAB-B01`): không phân biệt được ghế trẻ em trống thật với ghế có trẻ bị sót nhãn `person` (đã loại ca `oms_15` vì đã có box `#107` nằm trong `#106` và bị bắt bởi `ghe_tre_lech`). Khi kiểm ảnh thật 5 cờ này (`I-014`..`I-018`), **4/5 ca là ghế trống hợp lệ** (`oms_10, 18, 37, 39`), và **1 ca là lỗi sót nhãn trẻ cực kỳ quan trọng tại `oms_36` (`#237`, `I-014`)**. Vì vậy giữ mức `thap` làm hàng chờ bắt buộc mở ảnh.
  - `thu_tu_doc` (mức `thap`, 1 cờ ở `cab_1006` `122-188`): ở góc camera táp-lô khi tài xế ngửa đầu (`head=up`, kịch bản `DMS-06`), thứ tự dọc mắt/mũi đảo một phần là **hợp lệ** (`I-032`); chỉ giữ mức `thap` để đối chứng góc quay.
  - `lech_kich_ban` (mức `tb`, 3 cờ trên `CAB-B01`): đếm số sự kiện trong `events.csv` so với `kich_ban.csv`, nên cũng báo khi chính `events.csv` bị thiếu/thừa sự kiện đã có cờ khác (`cab_1003` thiếu 1 `eyes_closed`, `cab_1005` thừa 1 nháy mắt 6 frame, `cab_1007` trùng 2 dòng `eyes_closed`) — dùng để đối chiếu chéo với `kich_ban.csv`, không cộng dồn khi đếm lỗi mới.

### Tổng hợp 4 nhóm quy tắc nâng cao (+10 điểm): bằng chứng lỗi, mẫu hợp lệ đối chứng và giới hạn

| Nhóm quy tắc nâng cao | Bằng chứng lỗi tìm được (`CAB-B01` / `CAB-L01`) | Mẫu hợp lệ đối chứng (0 cờ nhầm) | Giới hạn của quy tắc & hướng khắc phục |
|---|---|---|---|
| **1. Danh tính nâng cao** (`danh_tinh_ten_nang_cao`, `danh_tinh_gps_nang_cao`, `danh_tinh_bien_so`) | `I-037` (`tran.thi.binh_dms03.mp4`), `I-039` (`cab_2078.mp4` tọa độ ẩn `21.0131, 105.7768`), `I-040` (`cab_2276.mp4` biển số `30A-512.34`) | `cab_2019.mp4` (`"GPS tắt khi thu"` không kèm số tọa độ -> 0 cờ), các tệp chuẩn `cab_2xxx.mp4` | Regex tên chữ thường mới phủ danh sách họ phổ biến không dấu; dễ bỏ sót tên có dấu tiếng Việt hoặc không theo mẫu `ho.ten_lot.ten` — cần kết hợp từ điển tên hoặc NER nội bộ khi mở rộng. |
| **2. MAR và kịch bản** (`mar_vs_nhan`, `lech_kich_ban`) | `I-035` (`cab_1008` đoạn `126-173` `MAR ~ 1.0` nhưng `mouth=closed/talk`); `lech_kich_ban` bắt sai lệch số sự kiện tại `cab_1003, 1005, 1007` | `cab_1005` đoạn `mouth=talk` (`MAR <= 0.295 < 0.65` -> 0 cờ); `cab_1007` đeo khẩu trang (`moitrong` `outside=1` -> bỏ qua an toàn) | Ngưỡng `MAR > 0.65` không bắt được ngáp nhẹ hoặc khi điểm môi bị `outside=1`; `lech_kich_ban` báo trùng khi `events.csv` đã có lỗi thiếu/chồng sự kiện. |
| **3. OMS nâng cao** (`seat_theo_hong`, `belt_khong_can_cu`, `ghe_tre_lech`, `ghe_tre_khong_tre`) | `I-004` (`oms_15` trẻ `#107` trong `#106` lệch `S5!=S4`), `I-011` (`oms_38` `#246` hông `S3!=S4`), `I-013` (`oms_33` che ngực vẫn gán `fastened`), `I-014` (`oms_36` `#237` sót box trẻ) | `oms_34` (che chân vẫn thấy vai & dây `fastened` -> 0 cờ), `oms_14`/`oms_25` (`child_seat` + `person` khớp ghế -> 0 cờ), `oms_10, 18, 37, 39` (ghế trẻ em trống được xác nhận hợp lệ `I-015`..`I-018`) | `seat_theo_hong` phụ thuộc tọa độ hông 12–13 và vùng ghế cố định trong `so_do_ghe.json`; `ghe_tre_khong_tre` không tự phân biệt được ghế trống thật hay sót nhãn trẻ nên bắt buộc giữ mức `thap` để người mở ảnh. |
| **4. Vị trí Bài 3** (`diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc`) | `I-021` (`cab_1001` f180–181 môi ngoài nhảy >18% bề rộng mặt), `I-033` (`cab_1007` f90 điểm 11 ngoài hộp mặt) | `cab_1007` đeo khẩu trang (`moingoai/moitrong` có `outside=1` được lọc qua `diem_dung_duoc()` -> 0 cờ); `I-032` (`cab_1006` ngửa đầu `head=up` camera táp-lô là hợp lệ đối chứng) | Chuyển động đầu xoay nhanh (yaw/pitch mạnh) trong 1 frame có thể kéo độ lệch tương đối gần 10%, và `thu_tu_doc` bị đảo hợp lệ khi camera đặt thấp (`taplo`) + `head=up` — đã chặn nhảy khi đổi `dao`/`out` và hạ `thu_tu_doc` xuống mức `thap`. |

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định**: **HOLD — Yêu cầu REWORK toàn diện trước khi Release** (tuyệt đối **KHÔNG Release** ở trạng thái hiện tại).
- **Lý do (dẫn mã issue)**:
  1. **Vi phạm pháp lý & ẩn danh dữ liệu (`hoso`, mức chặn cứng)**:
     - **5 clip thuộc phiếu `C021` (`P021`) đã rút đồng ý** (`trang_thai=da_rut`) vẫn còn trong manifest (`I-042`).
     - **12 dòng dữ liệu thật khác chưa đủ điều kiện pháp lý**: 2 clip thiếu `consent_id` (`I-041`), 4 clip `C045` do nhân viên tick hộ (`I-043`), 5 clip `C026` thiếu mục `rut_lai` (`I-044`), 1 clip `cab_2094.mp4` gắn sai phiếu `C001` của `P001` cho `P002` (`I-045`).
     - **5 trường hợp lộ PII/vị trí/biển số**: tên thật `Nguyen_Van_An` (`I-036`) và `tran.thi.binh` (`I-037`), tọa độ GPS/lat-lon (`I-038`, `I-039`), biển số `30A-512.34` (`I-040`).
  2. **Rò rỉ chia tập & thiếu hụt ma trận phủ (`hoso`)**: 3 ảnh `syn_0001..0003.png` nằm trong `test` và `P002` xuất hiện ở cả `train` (`cab_2074.mp4`) lẫn `test` (`cab_2094, 2177, 2239, 2259, 2280.mp4`) (`I-046`, `I-047`); 3 ô nhóm đeo khẩu trang thiếu so với mục tiêu 10 clip thật, trong đó `khau_trang|nang_gat` bằng `0/10` (`I-048`).
  3. **Lỗi nhãn DMS/Bài 3 và OMS mức `cao` ảnh hưởng trực tiếp huấn luyện**:
     - DMS/Bài 3: lệch sự kiện ngáp (`I-019`, `I-020`), thiếu sự kiện nhắm mắt (`I-025`), nhãn `eye=open` khi mắt nhắm kín (`I-026`), bỏ sót ngáp ~48 frame ở `cab_1008` (`I-035`), đảo trái/phải (`I-023`), thiếu skeleton (`I-030`), lặp `point_id` (`I-029`), điểm ngoài hộp (`I-033`), nhảy điểm (`I-021`), lóa kính (`I-024`), `gaze` trống (`I-027`), sự kiện đảo/chồng/quá ngắn (`I-022, I-028, I-034`).
     - OMS/Bài 1, 2, 4: trẻ ở ghế lái (`I-002`), trùng ghế/sai `seat` theo hông (`I-001, I-004, I-011`), thiếu `belt` (`I-003`), đoán `belt=fastened` khi che ngực (`I-013`), sót nhãn trẻ trong `child_seat` (`I-014`), thiếu/trùng/phủ tay mặt nạ dây (`I-005, I-006, I-007`), thiếu pose / đảo pose L-R / `occ+out` / thiếu `UNCERTAIN_SCOPE` (`I-008, I-009, I-010, I-012`).
- **Việc phải xong trước khi gửi khách**:
  1. **Xóa cứng** 5 clip và toàn bộ nhãn liên quan tới `C021/P021` (`da_rut`); tách **tạm giữ** 12 clip (`C045`, `C026`, `cab_2033`, `cab_2275`, `cab_2094`) cho tới khi có phiếu hợp lệ do người tham gia tự tick đúng người (`I-041`..`I-045`).
  2. **Ẩn danh hóa** tên file và xóa sạch tọa độ GPS, biển số khỏi `manifest.csv`; cập nhật đồng bộ `chia_tap.csv` (`I-036`..`I-040`).
  3. **Sửa chia tập**: chuyển `syn_0001..0003.png` về `train`, gom toàn bộ 6 clip của `P002` về một tập duy nhất (`I-046`, `I-047`), và lập kế hoạch thu bổ sung ít nhất 15 clip thật cho 3 ô `khau_trang` (`I-048`).
  4. **Rework nhãn DMS & OMS** theo danh sách `I-001`..`I-035` (giữ nguyên các ca hợp lệ `I-015..I-018` và `I-032`), sau đó chạy lại `src/kiem_cabin.py` đảm bảo **0 cờ mức `cao`** còn lỗi thật mới được duyệt `Release`.
