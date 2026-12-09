# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: **VPTT**
- Level/lớp: **K5 · L2–L3 (L23)**
- URL fork public: `https://github.com/vdprogramm/K5-L2-Day23-VPTT-Cabin-Data-QC`

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| `2A202603044` | Đinh Thành Vinh | Setup repo, tích hợp `src/kiem_cabin.py`, TODO-3/4/5 (DMS & Bài 3), quy tắc nhờ AI (`ket-qua/prompt_ai.md`), soát fork | Nguyễn Khánh Tùng |
| `2A202603144` | Nguyễn Khánh Tùng | TODO-1/2 (Hồ sơ: phiếu đồng ý, chia tập, ma trận phủ) + Danh tính nâng cao, rà soát/loại cờ nhầm hệ quả, kiểm thử `tests/test_qc.py`, tổng hợp Ô 4 (`group_report.md`) & quyết định lô | Phạm Đức Thọ |
| `2A202603130` | Võ Tiến Phát | TODO-6/7 (OMS Bài 2 mặt nạ dây & Bài 4 pose) + OMS nâng cao, mở ảnh xác nhận toàn bộ cờ OMS | Đinh Thành Vinh |
| `2A202603182` | Phạm Đức Thọ | Quy tắc nâng cao DMS (MAR/kịch bản, vị trí Bài 3), kiểm cờ DMS & mẫu ngoài cờ, hoàn thiện `ket-qua/issue_list.csv` | Võ Tiến Phát |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Đinh Thành Vinh & Nguyễn Khánh Tùng | `src/kiem_cabin.py`, kết quả lô luyện 40/40 (`100,0% recall`, `100,0% precision` bắt buộc trên `cham_report.py`), `ket-qua/prompt_ai.md`, `tests/test_qc.py` (14/14 test pass) |
| Đối chiếu cờ DMS, OMS và hồ sơ | Võ Tiến Phát & Phạm Đức Thọ | `ket-qua/issue_list.csv` (48 dòng `I-001..I-048`, đủ 10/10 OMS mức `cao`) & `ket-qua/issue/` (32 ảnh PNG) |
| Tổng hợp Ô 4 và quyết định lô | Nguyễn Khánh Tùng | `report/team/group_report.md`, quyết định **Hold / Rework** dẫn mã `I-001..I-048` |
| Soát fork và hồ sơ nộp | Đinh Thành Vinh & Nguyễn Khánh Tùng | `ket-qua/report_CAB-B01.csv` (68 cờ, 50 mức `cao`), `report/team/<MSSV>_<HoTen>.md`, `tests/test_qc.py` |
