"""Tests for the Day 23 grading and viewer regressions."""

import csv
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import cham_report as grade
import kiem_cabin as qc
import xem


class GradingTest(unittest.TestCase):
    def setUp(self):
        self.truth = [
            {"ma": "a", "phan": "dms", "doi_tuong": "test", "vi_tri": "12-16",
             "loai": "nhan_mat_sai", "la_loi": "1", "mo_ta": "test"},
            {"ma": "b", "phan": "dms", "doi_tuong": "test", "vi_tri": "13-18",
             "loai": "trung_point_id", "la_loi": "1", "mo_ta": "test"},
        ]

    def flag(self, rule, position="14"):
        return {"phan": "dms", "doi_tuong": "test", "vi_tri": position, "quy_tac": rule}

    def test_overlapping_location_does_not_match_other_type(self):
        result = grade.cham([self.flag("unknown")], self.truth)
        self.assertFalse(result[2])
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        result = grade.cham([self.flag("ear_vs_nhan")], self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)

    def test_duplicate_and_clip_warning_do_not_increase_recall(self):
        result = grade.cham([self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan", "")],
                            self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        self.assertEqual(result[-1], 1)

    def test_optional_false_positive_does_not_lower_required_precision(self):
        result = grade.cham([self.flag("ear_vs_nhan"), {"phan": "oms", "doi_tuong": "99", "vi_tri": "ann=99", "quy_tac": "ghe_tre_khong_tre"},
                             self.flag("mar_vs_nhan", "99")], self.truth)
        self.assertEqual(result[5][grade.BAT_BUOC], 0)
        self.assertEqual(result[5][grade.DIEM_CONG], 2)

    def test_csv_bom_and_invalid_position(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "report.csv"
            with file.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=sorted(grade.COT_REPORT))
                writer.writeheader()
                writer.writerow(self.flag("ear_vs_nhan"))
            self.assertEqual(grade.doc_bang(file, grade.COT_REPORT), [self.flag("ear_vs_nhan")])
            file.write_text("phan,doi_tuong,vi_tri,quy_tac\ndms,test,bad,ear_vs_nhan\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "khoảng a-b"):
                grade.doc_bang(file, grade.COT_REPORT)

    def test_report_comparison_ignores_order_and_preserves_counts_and_evidence(self):
        a = {**self.flag("ear_vs_nhan"), "muc": "cao", "bai": "Day 23", "chi_tiet": "a"}
        b = {**a, "vi_tri": "16"}
        self.assertEqual(grade.doi_chieu_report([a, b], [b, a]), (0, 0))
        self.assertEqual(grade.doi_chieu_report([a, b], [a, a]), (1, 1))
        self.assertEqual(grade.doi_chieu_report([a], [{**a, "muc": "tb"}]), (1, 1))

    def test_thresholds_are_closed_at_lower_bound(self):
        for recall, precision, points in ((.85, .75, 40), (.7, .6, 28), (.5, .4, 15), (.499, .399, 0)):
            self.assertEqual(grade.diem_script(recall, precision), points)


class StudentToolsTest(unittest.TestCase):
    def test_missing_age_can_be_reported_alongside_duplicate_seat(self):
        with patch.object(qc, "FLAGS", []):
            qc.oms_bai1_co_ban({"ten_lop": {1: "person"}, "anh": {1: [
                {"id": 1, "category_id": 1, "attributes": {"seat": "S1", "belt": "fastened"}},
                {"id": 2, "category_id": 1, "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
            ]}})
            self.assertEqual({flag["quy_tac"] for flag in qc.FLAGS}, {"thieu_thuoc_tinh", "trung_ghe"})

    def test_ffmpeg_no_output_is_an_error(self):
        with patch.dict(sys.modules, {"cv2": None}), patch.object(
            xem.subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout=b"", stderr=b"")
        ):
            with self.assertRaisesRegex(ValueError, "Không đọc được frame 9999"):
                xem.doc_frame("test.mp4", 9999)


def _lam_diem_mat_ear(ear_val, outside="0"):
    """Sinh 6 điểm mắt trái (14..21) giả lập có đúng tỷ lệ EAR mong muốn."""
    y_off = 10.0 * ear_val
    coords = {
        14: (100.0, 100.0),
        18: (120.0, 100.0),
        15: (106.0, 100.0 - y_off),
        21: (106.0, 100.0 + y_off),
        17: (114.0, 100.0 - y_off),
        19: (114.0, 100.0 + y_off),
    }
    return [
        {"point_id": str(pid), "x": f"{x:.2f}", "y": f"{y:.2f}",
         "occluded": "0", "outside": outside}
        for pid, (x, y) in coords.items()
    ]


class CabinQCRulesTest(unittest.TestCase):
    def test_todo4_ear_5_bad_and_5_good_synthetic(self):
        frames = {}
        diem = {}
        for idx in range(1, 6):
            clip = f"syn_bad_{idx}"
            frames[clip] = [{"clip": clip, "frame": str(f), "eye": "open"} for f in range(30)]
            for f in range(30):
                ear = 0.05 if 10 <= f <= 15 else 0.30
                diem[(clip, f)] = _lam_diem_mat_ear(ear)
        good_specs = [
            ("syn_good_1", lambda f: ("open", 0.30, "0")),
            ("syn_good_2", lambda f: ("open", 0.20, "0")),
            ("syn_good_3", lambda f: ("closed" if 10 <= f <= 19 else "open", 0.05 if 10 <= f <= 19 else 0.30, "0")),
            ("syn_good_4", lambda f: ("open", 0.05 if 10 <= f <= 12 else 0.30, "0")),
            ("syn_good_5", lambda f: ("open", 0.05 if 10 <= f <= 15 else 0.30, "1" if 10 <= f <= 15 else "0")),
        ]
        for clip, fn in good_specs:
            frames[clip] = []
            for f in range(30):
                eye, ear, out = fn(f)
                frames[clip].append({"clip": clip, "frame": str(f), "eye": eye})
                diem[(clip, f)] = _lam_diem_mat_ear(ear, outside=out)
        with patch.object(qc, "FLAGS", []):
            qc.todo4_dms_ear({"frames": frames, "diem": diem})
            bad_flags = [fl for fl in qc.FLAGS if fl["doi_tuong"].startswith("syn_bad_")]
            good_flags = [fl for fl in qc.FLAGS if fl["doi_tuong"].startswith("syn_good_")]
            self.assertEqual([(fl["doi_tuong"], fl["vi_tri"], fl["quy_tac"]) for fl in bad_flags],
                             [(f"syn_bad_{i}", "10-15", "ear_vs_nhan") for i in range(1, 6)])
            self.assertEqual(good_flags, [])

    def test_todo6_no_false_thieu_mat_na_when_seat_mislabeled(self):
        L = {
            "coco": {"images": [{"id": 1, "width": 1280, "height": 800}]},
            "ten_lop": {1: "person", 4: "seatbelt"},
            "vung_ghe": {"S2": [90, 430, 510, 800], "S3": [830, 120, 1100, 400], "S4": [530, 120, 750, 400]},
            "anh": {1: [
                {"id": 10, "category_id": 1, "attributes": {"seat": "S4", "belt": "fastened"}},
                {"id": 11, "category_id": 4, "attributes": {"part": "diagonal", "seat": "S3"}, "segmentation": []},
                {"id": 12, "category_id": 1, "attributes": {"seat": "S2", "belt": "fastened"}},
            ]},
            "pose": {
                10: {
                    6: {"x": "960", "y": "200", "occluded": "0", "outside": "0"},
                    12: {"x": "960", "y": "300", "occluded": "0", "outside": "0"},
                    13: {"x": "900", "y": "300", "occluded": "0", "outside": "0"},
                },
                12: {
                    6: {"x": "300", "y": "500", "occluded": "0", "outside": "0"},
                    12: {"x": "300", "y": "600", "occluded": "0", "outside": "0"},
                    13: {"x": "240", "y": "600", "occluded": "0", "outside": "0"},
                },
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(L)
            self.assertEqual([(fl["quy_tac"], fl["vi_tri"]) for fl in qc.FLAGS],
                             [("thieu_mat_na", "ann=12")])

    def test_todo3_no_false_su_kien_vs_frame_on_overlapping_duplicate(self):
        frs = [{"frame": str(f), "eye": "closed" if 150 <= f <= 185 else "open",
                "mouth": "closed", "head": "front", "gaze": "road"} for f in range(210)]
        L = {
            "frames": {"c1": frs, "c2": frs},
            "events": {
                "c1": [
                    {"row": "1", "event": "eyes_closed", "start": "150", "end": "185"},
                    {"row": "2", "event": "eyes_closed", "start": "156", "end": "194"},
                ],
                "c2": [
                    {"row": "3", "event": "eyes_closed", "start": "10", "end": "40"},
                ],
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo3_dms_su_kien_vs_frame(L)
            c1_rules = [fl["quy_tac"] for fl in qc.FLAGS if fl["doi_tuong"] == "c1"]
            c2_rules = [fl["quy_tac"] for fl in qc.FLAGS if fl["doi_tuong"] == "c2"]
            self.assertEqual(c1_rules, ["chong_lan"])
            self.assertIn("su_kien_vs_frame", c2_rules)

    def test_oms_advanced_no_cascading_duplicates(self):
        L = {
            "ten_lop": {1: "person", 2: "child_seat"},
            "vung_ghe": {"S3": [830, 120, 1100, 400], "S4": [530, 120, 750, 400], "S5": [180, 120, 450, 400]},
            "anh": {15: [
                {"id": 106, "category_id": 2, "bbox": [870, 175, 87, 155], "attributes": {"seat": "S3"}},
                {"id": 107, "category_id": 1, "bbox": [867, 202, 95, 122],
                 "attributes": {"seat": "S5", "age": "child", "belt": "unknown"}},
                {"id": 15, "category_id": 1, "bbox": [247, 132, 149, 194],
                 "attributes": {"seat": "S5", "age": "adult", "belt": "fastened"}},
                {"id": 18, "category_id": 1, "bbox": [566, 133, 151, 193],
                 "attributes": {"seat": "S5", "age": "adult", "belt": "fastened"}},
            ]},
            "pose": {
                107: {12: {"x": "930", "y": "290", "occluded": "0", "outside": "0"},
                      13: {"x": "890", "y": "290", "occluded": "0", "outside": "0"}},
                15: {6: {"x": "340", "y": "200", "occluded": "0", "outside": "0"},
                     12: {"x": "340", "y": "290", "occluded": "0", "outside": "0"},
                     13: {"x": "290", "y": "290", "occluded": "0", "outside": "0"}},
                18: {6: {"x": "660", "y": "200", "occluded": "0", "outside": "0"},
                     12: {"x": "660", "y": "290", "occluded": "0", "outside": "0"},
                     13: {"x": "610", "y": "290", "occluded": "0", "outside": "0"}},
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.tuychon_oms_nang_cao(L)
            self.assertEqual([(fl["quy_tac"], fl["vi_tri"]) for fl in qc.FLAGS],
                             [("ghe_tre_lech", "ann=107;106")])

    def test_hoso_advanced_identity_and_gps_trap(self):
        L = {"manifest": [
            {"file": "tran.thi.binh_dms03.mp4", "ghi_chu": ""},
            {"file": "cab_2078.mp4", "ghi_chu": "bãi thử 21.0131, 105.7768"},
            {"file": "cab_2276.mp4", "ghi_chu": "xe 30A-512.34, cửa trái"},
            {"file": "cab_2019.mp4", "ghi_chu": "GPS tắt khi thu"},
        ]}
        with patch.object(qc, "FLAGS", []):
            qc.hoso_danh_tinh_co_ban(L)
            qc.tuychon_danh_tinh_nang_cao(L)
            self.assertEqual(
                [(fl["doi_tuong"], fl["quy_tac"]) for fl in qc.FLAGS],
                [
                    ("tran.thi.binh_dms03.mp4", "danh_tinh_ten_nang_cao"),
                    ("cab_2078.mp4", "danh_tinh_gps_nang_cao"),
                    ("cab_2276.mp4", "danh_tinh_bien_so"),
                ],
            )

    def test_todo6_mask_overlap_and_wrist_in_diagonal(self):
        L = {
            "coco": {"images": [{"id": 2, "width": 200, "height": 200}]},
            "ten_lop": {1: "person", 4: "seatbelt"},
            "vung_ghe": {"S1": [0, 0, 200, 200]},
            "anh": {2: [
                {"id": 10, "category_id": 1, "attributes": {"seat": "S1", "belt": "fastened"}},
                {"id": 20, "category_id": 4, "attributes": {"part": "diagonal", "seat": "S1"},
                 "segmentation": [[20, 20, 80, 20, 80, 80, 20, 80]]},
                {"id": 21, "category_id": 4, "attributes": {"part": "lap", "seat": "S1"},
                 "segmentation": [[30, 30, 90, 30, 90, 90, 30, 90]]},
                {"id": 22, "category_id": 4, "attributes": {"part": "lap", "seat": "S2"},
                 "segmentation": [[120, 120, 160, 120, 160, 160, 120, 160]]},
            ]},
            "pose": {
                10: {
                    6: {"x": "70", "y": "30", "occluded": "0", "outside": "0"},
                    10: {"x": "50", "y": "50", "occluded": "0", "outside": "0"},
                    11: {"x": "55", "y": "55", "occluded": "1", "outside": "0"},
                },
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(L)
            self.assertEqual(
                [(fl["quy_tac"], fl["vi_tri"]) for fl in qc.FLAGS],
                [("mat_na_trung", "ann=20;21"), ("mat_na_phu_tay", "ann=20;10")],
            )

    def test_todo7_pose_checks_and_crossed_arms_exception(self):
        def _pt(x, y, occ="0", out="0", scope=""):
            return {"x": str(x), "y": str(y), "occluded": occ, "outside": out, "scope": scope}

        L = {
            "ten_lop": {1: "person"},
            "anh": {3: [
                {"id": 1, "category_id": 1, "attributes": {}},
                {"id": 2, "category_id": 1, "attributes": {}},
                {"id": 3, "category_id": 1, "attributes": {}},
                {"id": 4, "category_id": 1, "attributes": {}},
                {"id": 5, "category_id": 1, "attributes": {}},
            ]},
            "pose": {
                # #1 thiếu pose hoàn toàn -> thieu_pose
                # #2 khoanh tay hợp lệ (vai/hông đúng L<R, cổ tay 10-11 bắt chéo) -> 0 cờ
                2: {
                    1: _pt(100, 50), 2: _pt(110, 45), 3: _pt(90, 45), 4: _pt(115, 50), 5: _pt(85, 50),
                    6: _pt(130, 100), 7: _pt(70, 100), 10: _pt(80, 150), 11: _pt(120, 150),
                    12: _pt(125, 190), 13: _pt(75, 190),
                },
                # #3 đảo vai L>R và điểm 14 vừa occluded vừa outside -> pose_occ_out + pose_dao_lr
                3: {
                    1: _pt(100, 50), 2: _pt(110, 45), 3: _pt(90, 45), 4: _pt(115, 50), 5: _pt(85, 50),
                    6: _pt(70, 100), 7: _pt(130, 100), 14: _pt(120, 240, occ="1", out="1"),
                },
                # #4 chỉ 5 điểm đầu Visible, thiếu scope -> pose_thieu_scope
                4: {1: _pt(100, 50), 2: _pt(110, 45), 3: _pt(90, 45), 4: _pt(115, 50), 5: _pt(85, 50)},
                # #5 chỉ 5 điểm đầu Visible nhưng đã gắn UNCERTAIN_SCOPE -> 0 cờ
                5: {
                    1: _pt(100, 50, scope="UNCERTAIN_SCOPE"), 2: _pt(110, 45, scope="UNCERTAIN_SCOPE"),
                    3: _pt(90, 45, scope="UNCERTAIN_SCOPE"), 4: _pt(115, 50, scope="UNCERTAIN_SCOPE"),
                    5: _pt(85, 50, scope="UNCERTAIN_SCOPE"),
                },
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo7_bai4_pose(L)
            self.assertEqual(
                [(fl["vi_tri"], fl["quy_tac"]) for fl in qc.FLAGS],
                [
                    ("ann=1", "thieu_pose"),
                    ("ann=3", "pose_occ_out"),
                    ("ann=3", "pose_dao_lr"),
                    ("ann=4", "pose_thieu_scope"),
                ],
            )

    def test_issue_list_oms_coverage_and_evidence_images(self):
        root = Path(__file__).resolve().parents[1]
        with (root / "ket-qua" / "report_CAB-B01.csv").open(encoding="utf-8", newline="") as f:
            report_rows = list(csv.DictReader(f))
        with (root / "ket-qua" / "issue_list.csv").open(encoding="utf-8", newline="") as f:
            issue_rows = list(csv.DictReader(f))
        self.assertGreaterEqual(len(issue_rows), 20)
        issue_keys = {
            (r["phan"], r["doi_tuong"], r["vi_tri"], r["quy_tac_script"])
            for r in issue_rows
        }
        oms_high = [r for r in report_rows if r["phan"] == "oms" and r["muc"] == "cao"]
        self.assertTrue(oms_high)
        for row in oms_high:
            self.assertIn((row["phan"], row["doi_tuong"], row["vi_tri"], row["quy_tac"]), issue_keys)
        for row in issue_rows:
            ev = row["anh_cat_hoac_toa_do"]
            if ev.startswith("ket-qua/"):
                self.assertTrue((root / ev).is_file(), f"Thiếu ảnh bằng chứng: {ev}")

    def test_cab_l01_perfect_required_score_and_b01_report_reproducible(self):
        root = Path(__file__).resolve().parents[1]
        funcs = (
            qc.hoso_danh_tinh_co_ban, qc.dms_bang_su_kien, qc.oms_bai1_co_ban,
            qc.todo1_hoso_phieu, qc.todo2_hoso_chia_tap_ma_tran,
            qc.todo3_dms_su_kien_vs_frame, qc.todo4_dms_ear,
            qc.todo5_bai3_cau_truc, qc.todo6_bai2_mat_na, qc.todo7_bai4_pose,
            qc.tuychon_danh_tinh_nang_cao, qc.tuychon_dms_mar_kich_ban,
            qc.tuychon_oms_nang_cao, qc.tuychon_bai3_vi_tri,
        )
        with patch.object(qc, "FLAGS", []):
            L_l01 = qc.nap_lo(str(root / "luyen" / "CAB-L01"))
            for fn in funcs:
                fn(L_l01)
            dap_an = grade.doc_bang(root / "luyen" / "dap_an_CAB-L01.csv", grade.COT_DAP_AN)
            _, _, _, tong_loi, dung, nham, _, _, _ = grade.cham(qc.FLAGS, dap_an)
            rec_req = grade.ti_le(dung[grade.BAT_BUOC], tong_loi[grade.BAT_BUOC])
            prec_req = grade.ti_le(dung[grade.BAT_BUOC], dung[grade.BAT_BUOC] + nham[grade.BAT_BUOC])
            rec_bon = grade.ti_le(dung[grade.DIEM_CONG], tong_loi[grade.DIEM_CONG])
            self.assertEqual(rec_req, 1.0)
            self.assertEqual(prec_req, 1.0)
            self.assertEqual(grade.diem_script(rec_req, prec_req), 40)
            self.assertEqual(rec_bon, 1.0)
        with patch.object(qc, "FLAGS", []):
            L_b01 = qc.nap_lo(str(root / "lo" / "CAB-B01"))
            for fn in funcs:
                fn(L_b01)
            submitted = grade.doc_bang(root / "ket-qua" / "report_CAB-B01.csv", grade.COT_DOI_CHIEU)
            self.assertEqual(grade.doi_chieu_report(qc.FLAGS, submitted), (0, 0))


if __name__ == "__main__":
    unittest.main()
