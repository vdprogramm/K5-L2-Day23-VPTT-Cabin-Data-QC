# Quy tắc nhờ trợ lý AI viết (Day 23 · chặng 4)

Nhóm **VPTT** chọn nhờ AI viết quy tắc kiểm **`ear_vs_nhan`** (TODO-4: đối chiếu EAR từ Bài 3 với nhãn `eye` trong DMS theo ngưỡng động của từng clip). Toàn bộ prompt chỉ cung cấp tên tệp, tên cột, đơn vị và quy tắc từ guideline — **tuyệt đối không dán ảnh mặt hay video**.

---

## Prompt 4 phần gửi trợ lý AI

1. **Dữ liệu vào**:
   - `dms/frames.csv`: cột `clip`, `frame`, `eye` (`open | half | closed | occluded`), `mouth`, `head`, `gaze`, tốc độ `30 fps`.
   - `dms/face_points.csv`: cột `clip`, `frame`, `group`, `skeleton`, `point_id` (`0..49`), `x`, `y`, `occluded` (`0/1`), `outside` (`0/1`).
   - Dữ liệu mẫu giả danh hóa (chỉ tên cột và tọa độ số giả lập, không có ảnh mặt):
     `clip="syn_01", frame=10, point_id=14..21, x=100.0..120.0, y=95.0..105.0, occluded=0, outside=0`.

2. **Quy tắc (trích từ guideline Day 21 & Day 23)**:
   - Mắt trái theo ảnh (`mattrai`): các điểm `14..21`, khoé `(14, 18)`, hai cặp đứng `(15, 21)` và `(17, 19)`.
   - Mắt phải theo ảnh (`matphai`): các điểm `22..29`, khoé `(22, 26)`, hai cặp đứng `(23, 29)` và `(25, 27)`.
   - Công thức `EAR = (kc(p_a1, p_b1) + kc(p_a2, p_b2)) / (2 * kc(khoe_1, khoe_2))`, chỉ tính khi cả 6 điểm có tọa độ hợp lệ và `outside == "0"`.
   - Với **từng clip và từng mắt**, lấy `nguong_mo = median(EAR của các frame eye=open trong chính clip đó)`.
   - Cờ mọi đoạn liên tiếp **>= 5 frame** có `eye == "open"` nhưng `EAR < 0.45 * nguong_mo`.

3. **Kết quả ra**:
   - Thêm dòng vào `ket-qua/report_CAB-B01.csv` với 7 cột: `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`.
   - Trong đó `phan="dms"`, `doi_tuong=<clip>`, `vi_tri="<start>-<end>"` (tính cả hai đầu), `quy_tac="ear_vs_nhan"`, `muc="cao"`, `bai="DMS × Bài 3"`.

4. **Ràng buộc**:
   - Chỉ dùng thư viện chuẩn Python (`csv`, `math`, `statistics`).
   - Mỗi hàm kiểm gọn, rõ ràng, không đọc ảnh hay video.

---

## Code sinh ra và các điểm nhóm đã sửa sau khi rà soát

Đoạn xử lý cốt lõi tích hợp trong `todo4_dms_ear(L)` tại [src/kiem_cabin.py](../../src/kiem_cabin.py):

```python
med = {m: (statistics.median(v) if v else None) for m, v in open_vals.items()}
bad = []
for idx_m, mat in enumerate(("mattrai", "matphai")):
    if not med[mat]:
        continue
    thr = 0.45 * med[mat]
    low = [int(r["frame"]) for r in frs
           if r["eye"] == "open" and ears[int(r["frame"])][idx_m] is not None
           and ears[int(r["frame"])][idx_m] < thr]
    for s, e in gop_frame(low):
        if e - s + 1 >= 5:
            bad.append((s, e, mat))
```

Những chỗ nhóm phải chỉnh sửa từ bản AI viết ban đầu trước khi tích hợp vào `src/kiem_cabin.py`:
1. **Không dùng ngưỡng cứng `EAR < 0.2`**: bản nháp đầu AI có nhánh fallback `0.2`, dễ cờ nhầm người đeo kính có EAR mở tự nhiên chỉ ~`0.21` (bẫy `ear_thap_do_kinh` ở `cab_9002` và `cab_1003`). Nhóm giữ tuyệt đối quy tắc `0.45 * median(EAR lúc eye=open của chính clip đó)`.
2. **Lọc `outside == "0"` trước khi tính EAR**: AI ban đầu chỉ kiểm tra `x != ""`, nên khi có điểm `outside=1` vẫn đưa vào tính EAR. Nhóm dùng `diem_dung_duoc()` lọc `x != "" and outside == "0"`.
3. **Gộp đoạn giao nhau giữa hai mắt**: khi cả hai mắt đều tụt EAR ở cùng một đoạn (ví dụ mắt nhắm thật ở `cab_1004` frame `92-109`), bản AI xuất 2 dòng trùng cho 2 mắt làm giảm precision. Nhóm gộp khoảng giao nhau của `mattrai` và `matphai` thành một cờ duy nhất và ghi rõ tên mắt trong `chi_tiet`.

---

## Thử trước khi tin (chạy kiểm thử tự động trong `tests/test_qc.py`)

Kiểm thử được tự động hoá trong `CabinQCRulesTest.test_todo4_ear_5_bad_and_5_good_synthetic` tại [tests/test_qc.py](../../tests/test_qc.py) (chạy trực tiếp bằng `python -m unittest tests/test_qc.py -v`), trên 10 clip tổng hợp (mỗi clip 30 frame, chỉ dùng tọa độ giả lập cho 6 điểm mắt):

### Bộ thử 1 — 5 ca SAI cố ý (kỳ vọng: đúng 5 cờ)
- `syn_bad_1`..`syn_bad_5`: mỗi clip có 24 frame mở bình thường (`EAR = 0.30`, `eye = open`) và đoạn 6 frame (`10-15`) mắt trái bị tụt xuống `EAR = 0.05` (`< 0.45 * 0.30 = 0.135`) trong khi vẫn gán nhãn `eye = open`.
- **Kết quả chạy thực tế từ `todo4_dms_ear` (`qc.FLAGS`)**: ra đúng **5 cờ**:
  - `('dms', 'syn_bad_1', '10-15', 'ear_vs_nhan', 'cao', 'DMS × Bài 3', 'eye=open nhưng EAR mattrai < 45% trung vị clip')`
  - `('dms', 'syn_bad_2', '10-15', 'ear_vs_nhan', 'cao', 'DMS × Bài 3', 'eye=open nhưng EAR mattrai < 45% trung vị clip')`
  - `('dms', 'syn_bad_3', '10-15', 'ear_vs_nhan', 'cao', 'DMS × Bài 3', 'eye=open nhưng EAR mattrai < 45% trung vị clip')`
  - `('dms', 'syn_bad_4', '10-15', 'ear_vs_nhan', 'cao', 'DMS × Bài 3', 'eye=open nhưng EAR mattrai < 45% trung vị clip')`
  - `('dms', 'syn_bad_5', '10-15', 'ear_vs_nhan', 'cao', 'DMS × Bài 3', 'eye=open nhưng EAR mattrai < 45% trung vị clip')`

### Bộ thử 2 — 5 ca ĐÚNG (kỳ vọng: đúng 0 cờ)
1. `syn_good_1`: mở mắt bình thường cả clip (`EAR = 0.30`, `eye = open`).
2. `syn_good_2`: người đeo kính có EAR khi mở thấp đều (`EAR = 0.20`, `eye = open`) — không tụt dưới 45% trung vị của chính mình.
3. `syn_good_3`: nhắm mắt thật 10 frame (`EAR = 0.05`) và nhãn gán đúng `eye = closed`.
4. `syn_good_4`: chớp mắt nhanh 3 frame (`10-12`, `< 5` frame) có `EAR = 0.05`.
5. `syn_good_5`: đoạn `10-15` điểm có `outside = 1` nên không dùng để tính EAR.
- **Kết quả chạy thực tế**: ra đúng **0 cờ** (`[]`).
