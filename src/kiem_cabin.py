"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
_RE_TEN_CB = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
_RE_GPS_CB = re.compile(r"(?i)\bgps\b[^0-9-]{0,12}-?\d{1,2}\.\d+")

def hoso_danh_tinh_co_ban(L):
    """Kiểm tên thật dạng Ho_Ten và chữ GPS kèm toạ độ thực (tránh cờ nhầm 'GPS tắt')."""
    for r in L["manifest"]:
        for col in ("file", "ghi_chu"):
            val = r[col]
            if _RE_TEN_CB.search(val):
                flag("hoso", r["file"], col, "danh_tinh_ten", "cao", "Ô 2", f"tên thật trong {col}: {val}")
            if _RE_GPS_CB.search(val):
                flag("hoso", r["file"], col, "danh_tinh_gps", "cao", "Ô 2", f"toạ độ GPS trong {col}: {val}")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
_MUC_PHIEU = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")

def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Kiểm phiếu đồng ý thật sự cho các dòng source=real."""
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        cid = r["consent_id"]
        if not cid:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "clip thật thiếu consent_id")
            continue
        if cid not in L["phieu"]:
            flag("hoso", r["file"], "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"mã phiếu {cid} không tồn tại")
            continue
        p = L["phieu"][cid]
        if p["person_id"] != r["person_id"]:
            flag("hoso", r["file"], "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} của {p['person_id']} nhưng clip gắn {r['person_id']}")
            continue
        ly_do = []
        if p["trang_thai"] == "da_rut":
            ly_do.append("đã rút đồng ý")
        thieu_muc = [m for m in _MUC_PHIEU if p[m] != "1"]
        if thieu_muc:
            ly_do.append("thiếu mục " + ",".join(thieu_muc))
        if p["nguoi_tick"] != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p['nguoi_tick']}")
        if ly_do:
            flag("hoso", r["file"], "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid} ({r['person_id']}): " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3). Kiểm synthetic ở test, rò rỉ person_id giữa train/test, và ô ma trận phủ thiếu."""
    man_by_file = {r["file"]: r for r in L["manifest"]}
    person_splits = defaultdict(set)
    for f, split in L["chia_tap"].items():
        r = man_by_file.get(f)
        if not r:
            continue
        if r["source"] != "real" and split == "test":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3", f"{f} (source={r['source']}) nằm ở test")
        if r["person_id"]:
            person_splits[r["person_id"]].add(split)
    for pid, splits in sorted(person_splits.items()):
        if len(splits) > 1:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3", f"{pid} xuất hiện ở {sorted(splits)}")
    dem = Counter()
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        nguoi = L["nguoi"].get(r["person_id"], {})
        pk = nguoi.get("phu_kien", "")
        if pk:
            dem[(pk, r["light"])] += 1
    muc_tieu = L["muc_tieu"]["muc_tieu_moi_o"]
    for pk in L["muc_tieu"]["hang"]:
        for lt in L["muc_tieu"]["cot"]:
            if dem[(pk, lt)] < muc_tieu:
                flag("hoso", "ma_tran", f"{pk}|{lt}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {lt}: {dem[(pk, lt)]} < {muc_tieu}")

def _gop_khoang_va_co(clip, frames, quy_tac, muc, bai, mo_ta_fn):
    for s, e in gop_frame(frames):
        flag("dms", clip, f"{s}-{e}", quy_tac, muc, bai, mo_ta_fn(s, e))

def _su_kien_khop_frame(ten, seg):
    """Kiểm tra một đoạn frame có thỏa điều kiện khớp nhãn sự kiện không."""
    if ten == "eyes_closed":
        return not any(r["eye"] == "open" for r in seg)
    if ten == "yawn":
        return sum(r["mouth"] == "yawn" for r in seg) * 2 >= len(seg)
    if ten == "phone":
        return sum(r["gaze"] == "phone" for r in seg) * 2 >= len(seg)
    return True

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu 2 chiều events ↔ frames, nhãn ngoài GIA_TRI, và sự kiện chồng lấn."""
    for clip, frs in L["frames"].items():
        frame_map = {int(r["frame"]): r for r in frs}
        invalid_frames = [
            int(r["frame"]) for r in frs
            if any(r[col] not in vals for col, vals in GIA_TRI.items())
        ]
        _gop_khoang_va_co(clip, invalid_frames, "gia_tri_khong_hop_le", "cao", "DMS",
                          lambda s, e: f"nhãn frame ngoài GIA_TRI tại {s}-{e}")
        evs_valid = defaultdict(list)
        evs_span = defaultdict(list)
        evs_checked = defaultdict(list)
        for ev in L["events"].get(clip, []):
            s, t, ten = int(ev["start"]), int(ev["end"]), ev["event"]
            if ten not in SU_KIEN:
                continue
            evs_span[ten].append((min(s, t), max(s, t)))
            if t < s:
                continue
            evs_valid[ten].append((s, t, ev["row"]))
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue
            seg = [frame_map[f] for f in range(s, t + 1) if f in frame_map]
            if not seg:
                continue
            evs_checked[ten].append((s, t, ev["row"], seg, _su_kien_khop_frame(ten, seg)))
        for ten, checked in evs_checked.items():
            for s, t, row, seg, khop in checked:
                if khop:
                    continue
                if any(row2 != row and khop2 and s <= t2 and s2 <= t
                       for s2, t2, row2, _, khop2 in checked):
                    continue
                if ten == "eyes_closed":
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row}: sự kiện eyes_closed chứa frame eye=open")
                elif ten == "yawn":
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row}: sự kiện yawn có <50% frame mouth=yawn")
                elif ten == "phone":
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row}: sự kiện phone có <50% frame gaze=phone")
        for ten, lst in evs_valid.items():
            lst.sort()
            for (s1, t1, r1), (s2, t2, r2) in zip(lst, lst[1:]):
                if s2 <= t1:
                    flag("dms", clip, f"{s2}-{min(t1, t2)}", "chong_lan", "cao", "DMS",
                         f"{ten} dòng {r1} và {r2} chồng nhau")
        for col, val, ev_name, min_len in (("eye", "closed", "eyes_closed", 16),
                                           ("mouth", "yawn", "yawn", 30),
                                           ("gaze", "phone", "phone", 30)):
            for i0, i1 in runs([r[col] == val for r in frs]):
                f0, f1 = int(frs[i0]["frame"]), int(frs[i1]["frame"])
                do_dai = i1 - i0 + 1
                if do_dai < min_len:
                    continue
                covered = sum(
                    1 for idx in range(i0, i1 + 1)
                    if any(s <= int(frs[idx]["frame"]) <= t for s, t in evs_span[ev_name])
                )
                if covered * 2 < do_dai:
                    flag("dms", clip, f"{f0}-{f1}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{col}={val} liên tục {do_dai} frame nhưng thiếu sự kiện {ev_name}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye theo trung vị từng mắt của chính clip."""
    for clip, frs in L["frames"].items():
        ears = {}
        open_vals = {"mattrai": [], "matphai": []}
        for r in frs:
            f = int(r["frame"])
            pts = diem_dung_duoc(L, clip, f)
            el, er = ear_mat(pts, "mattrai"), ear_mat(pts, "matphai")
            ears[f] = (el, er)
            if r["eye"] == "open":
                if el is not None: open_vals["mattrai"].append(el)
                if er is not None: open_vals["matphai"].append(er)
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
        # Gộp hai mắt nếu đoạn trùng nhau để tránh nhân đôi cờ cùng một lỗi
        bad.sort()
        merged = []
        for s, e, mat in bad:
            if merged and s <= merged[-1][1] + 1:
                merged[-1][1] = max(merged[-1][1], e)
                merged[-1][2].add(mat)
            else:
                merged.append([s, e, {mat}])
        for s, e, mats in merged:
            flag("dms", clip, f"{s}-{e}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                 f"eye=open nhưng EAR {', '.join(sorted(mats))} < 45% trung vị clip")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3). Trùng Point ID, thiếu skeleton, Occluded+Outside, đảo trái/phải theo ảnh."""
    for clip, frs in L["frames"].items():
        trung_f, thieu_f, oo_f, dao_f = [], [], [], []
        for r in frs:
            f = int(r["frame"])
            rows = L["diem"].get((clip, f), [])
            if not rows:
                continue
            seen_by_grp = defaultdict(set)
            dup = False
            sk_present = set()
            oo = False
            for p in rows:
                pid = int(p["point_id"])
                grp = p.get("group", "")
                if pid in seen_by_grp[grp]:
                    dup = True
                seen_by_grp[grp].add(pid)
                sk_present.add(p["skeleton"])
                if p["occluded"] == "1" and p["outside"] == "1":
                    oo = True
            if dup:
                trung_f.append(f)
            if set(SKELETON) - sk_present:
                thieu_f.append(f)
            if oo:
                oo_f.append(f)
            pts = diem_dung_duoc(L, clip, f)
            for l_sk, r_sk in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                lx = [pts[p][0] for p in SKELETON[l_sk] if p in pts]
                rx = [pts[p][0] for p in SKELETON[r_sk] if p in pts]
                if lx and rx and (sum(lx) / len(lx)) >= (sum(rx) / len(rx)):
                    dao_f.append(f)
                    break
        _gop_khoang_va_co(clip, trung_f, "trung_point_id", "cao", "Bài 3",
                          lambda s, e: f"lặp point_id trong group ({s}-{e})")
        _gop_khoang_va_co(clip, thieu_f, "thieu_skeleton", "cao", "Bài 3",
                          lambda s, e: f"thiếu skeleton Bài 3 ({s}-{e})")
        _gop_khoang_va_co(clip, oo_f, "occ_va_out", "cao", "Bài 3",
                          lambda s, e: f"điểm vừa occluded=1 vừa outside=1 ({s}-{e})")
        _gop_khoang_va_co(clip, dao_f, "dao_trai_phai", "cao", "Bài 3",
                          lambda s, e: f"đảo trái/phải theo ảnh ({s}-{e})")

def _ghe_theo_hong(L, person_id):
    """Xác định tên vùng ghế dựa trên trung điểm cặp hông (pose 12, 13)."""
    pts = L["pose"].get(person_id, {})
    if 12 in pts and 13 in pts:
        p12, p13 = pts[12], pts[13]
        if p12["x"] != "" and p13["x"] != "" and p12["outside"] == "0" and p13["outside"] == "0":
            hx = (float(p12["x"]) + float(p13["x"])) / 2
            hy = (float(p12["y"]) + float(p13["y"])) / 2
            for s_name, (vx1, vy1, vx2, vy2) in L["vung_ghe"].items():
                if vx1 <= hx <= vx2 and vy1 <= hy <= vy2:
                    return s_name
    return None

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2). Mặt nạ dây an toàn: thiếu dây chéo, phủ cổ tay Visible, mặt nạ trùng > 30%."""
    imgs_by_id = {im["id"]: im for im in L["coco"]["images"]}
    ten = L["ten_lop"]
    for img_id, anns in L["anh"].items():
        im_info = imgs_by_id[img_id]
        w, h = im_info["width"], im_info["height"]
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        diag_seats = {b.get("attributes", {}).get("seat")
                      for b in belts if b.get("attributes", {}).get("part") == "diagonal"}
        for p in persons:
            at = p.get("attributes", {})
            pts = L["pose"].get(p["id"], {})
            sh_ok = (not pts) or any(pt in pts and pts[pt]["x"] != "" and pts[pt]["occluded"] == "0"
                                     and pts[pt]["outside"] == "0" for pt in (6, 7))
            seat = at.get("seat")
            hip_seat = _ghe_theo_hong(L, p["id"])
            if (at.get("belt") == "fastened" and sh_ok and seat not in diag_seats
                    and (hip_seat is None or hip_seat not in diag_seats)):
                flag("oms", img_id, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"ghế {seat} belt=fastened nhưng thiếu mặt nạ diagonal")
        masks = {}
        for b in belts:
            im = Image.new("L", (w, h), 0)
            dr = ImageDraw.Draw(im)
            for poly in b.get("segmentation", []):
                pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)]
                if len(pts) >= 3:
                    dr.polygon(pts, fill=1)
            masks[b["id"]] = np.array(im, dtype=bool)
        for i in range(len(belts)):
            for j in range(i + 1, len(belts)):
                b1, b2 = belts[i], belts[j]
                m1, m2 = masks[b1["id"]], masks[b2["id"]]
                a1, a2 = int(m1.sum()), int(m2.sum())
                if min(a1, a2) > 0:
                    inter = int((m1 & m2).sum())
                    if inter / min(a1, a2) > 0.30:
                        flag("oms", img_id, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                             f"hai mặt nạ trùng {inter / min(a1, a2):.0%} (>30%)")
        for b in belts:
            if b.get("attributes", {}).get("part") != "diagonal":
                continue
            m = masks[b["id"]]
            for p in persons:
                pts = L["pose"].get(p["id"], {})
                for wr in (10, 11):
                    r_pt = pts.get(wr)
                    if r_pt and r_pt["x"] != "" and r_pt["occluded"] == "0" and r_pt["outside"] == "0":
                        wx, wy = int(round(float(r_pt["x"]))), int(round(float(r_pt["y"])))
                        if 0 <= wx < w and 0 <= wy < h and m[wy, wx]:
                            flag("oms", img_id, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                                 f"mặt nạ dây #{b['id']} phủ lên cổ tay Visible (điểm {wr} của #{p['id']})")
                            break

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4). Thiếu pose, Occluded+Outside, thiếu UNCERTAIN_SCOPE, đảo L/R vai & hông."""
    ten = L["ten_lop"]
    for img_id, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            pid = a["id"]
            pts = L["pose"].get(pid, {})
            if not pts:
                flag("oms", img_id, f"ann={pid}", "thieu_pose", "cao", "Bài 4", "person không có pose 17 điểm")
                continue
            oo = [pt for pt, r in pts.items() if r["occluded"] == "1" and r["outside"] == "1"]
            if oo:
                flag("oms", img_id, f"ann={pid}", "pose_occ_out", "cao", "Bài 4",
                     f"điểm {oo} vừa occluded=1 vừa outside=1")
            vis = sum(1 for r in pts.values() if r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0")
            head_ok = any(pt in pts and pts[pt]["x"] != "" and pts[pt]["outside"] == "0" for pt in MOC_DAU)
            scopes = {r["scope"] for r in pts.values() if r["scope"]}
            if vis < NGUONG_POSE_VISIBLE and head_ok and "UNCERTAIN_SCOPE" not in scopes:
                flag("oms", img_id, f"ann={pid}", "pose_thieu_scope", "tb", "Bài 4",
                     f"chỉ {vis}/17 điểm Visible nhưng thiếu scope=UNCERTAIN_SCOPE")
            for r_pt, l_pt in ((6, 7), (12, 13)):
                if r_pt in pts and l_pt in pts:
                    pr, pl = pts[r_pt], pts[l_pt]
                    if (pr["x"] != "" and pl["x"] != "" and pr["outside"] == "0" and pl["outside"] == "0"
                            and float(pl["x"]) > float(pr["x"])):
                        flag("oms", img_id, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4",
                             f"đảo L/R theo ảnh ở cặp ({l_pt},{r_pt})")
                        break

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
_RE_TEN_NC = re.compile(
    r"(?i)\b(?:nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly)[._][a-z]+(?:[._][a-z]+)+"
)
_RE_GPS_NC = re.compile(r"(?<!\d)(-?\d{1,2}\.\d{3,})\s*[,;\s]\s*(-?\d{1,3}\.\d{3,})(?!\d)")
_RE_BIEN_SO = re.compile(r"\b\d{2}[A-Z]\d?[-.\s]?\d{3}\.?\d{2}\b|\b\d{2}[A-Z]-\d{4,5}\b")

def tuychon_danh_tinh_nang_cao(L):
    """(+) Mẫu tên chữ thường có dấu chấm/gạch dưới, toạ độ không kèm chữ GPS, và biển số xe."""
    for r in L["manifest"]:
        for col in ("file", "ghi_chu"):
            val = r[col]
            if not _RE_TEN_CB.search(val) and _RE_TEN_NC.search(val):
                flag("hoso", r["file"], col, "danh_tinh_ten_nang_cao", "cao", "Ô 2 (+)",
                     f"tên người dạng chữ thường trong {col}: {val}")
            if not _RE_GPS_CB.search(val):
                m = _RE_GPS_NC.search(val)
                if m and abs(float(m.group(1))) <= 90 and abs(float(m.group(2))) <= 180:
                    flag("hoso", r["file"], col, "danh_tinh_gps_nang_cao", "cao", "Ô 2 (+)",
                         f"toạ độ không kèm chữ GPS trong {col}: {val}")
            if _RE_BIEN_SO.search(val):
                flag("hoso", r["file"], col, "danh_tinh_bien_so", "cao", "Ô 2 (+)",
                     f"biển số xe trong {col}: {val}")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR môi trong cao >= 10 frame khi mouth != yawn; số sự kiện khác kich_ban.csv."""
    for clip, frs in L["frames"].items():
        bad = []
        for r in frs:
            f = int(r["frame"])
            m = mar(diem_dung_duoc(L, clip, f))
            bad.append(r["mouth"] != "yawn" and m is not None and m > 0.65)
        for i0, i1 in runs(bad):
            if i1 - i0 + 1 >= 10:
                flag("dms", clip, f"{frs[i0]['frame']}-{frs[i1]['frame']}", "mar_vs_nhan", "tb",
                     "DMS × Bài 3 (+)", f"MAR > 0.65 liên tục {i1-i0+1} frame nhưng mouth != yawn")
    man_by_file = {r["file"]: r for r in L["manifest"]}
    for clip in sorted(L["frames"]):
        m = man_by_file.get(clip + ".mp4")
        if not m or m["scenario"] not in L["kich_ban"]:
            continue
        spec = L["kich_ban"][m["scenario"]]["su_kien_ky_vong"].strip()
        expected = Counter()
        if spec and spec != "-":
            for part in spec.split(";"):
                k, v = part.split("=")
                expected[k.strip()] = int(v.strip())
        actual = Counter(ev["event"] for ev in L["events"].get(clip, []))
        if actual != expected:
            flag("dms", clip, "", "lech_kich_ban", "tb", "DMS × Ô 1 (+)",
                 f"{m['scenario']} kỳ vọng {dict(expected)} nhưng có {dict(actual)}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông, belt không căn cứ vai, child_seat lệch seat, child_seat không trẻ."""
    ten = L["ten_lop"]
    for img_id, anns in L["anh"].items():
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        cseats = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        person_seats = {p.get("attributes", {}).get("seat") for p in persons}
        ghe = defaultdict(list)
        for p in persons:
            s = p.get("attributes", {}).get("seat")
            if s:
                ghe[s].append(p)
        trung_ghe_ids = set()
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                trung_ghe_ids.update(p["id"] for p in ps)
        cs_co_person_inside = set()
        ghe_tre_lech_pids = set()
        for p in persons:
            at = p.get("attributes", {})
            px, py, pw, ph = p["bbox"]
            pcx, pcy = px + pw / 2, py + ph / 2
            for cs in cseats:
                cx, cy, cw, ch = cs["bbox"]
                if cx <= pcx <= cx + cw and cy <= pcy <= cy + ch:
                    cs_co_person_inside.add(cs["id"])
                    cs_seat = cs.get("attributes", {}).get("seat")
                    if cs_seat and at.get("seat") != cs_seat:
                        ghe_tre_lech_pids.add(p["id"])
                        flag("oms", img_id, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "cao", "Bài 1 (+)",
                             f"person ở trong child_seat #{cs['id']} ({cs_seat}) nhưng gắn seat={at.get('seat')}")
        for p in persons:
            at = p.get("attributes", {})
            pts = L["pose"].get(p["id"], {})
            hip_seat = _ghe_theo_hong(L, p["id"])
            if (p["id"] not in trung_ghe_ids and p["id"] not in ghe_tre_lech_pids
                    and hip_seat and hip_seat != at.get("seat")):
                flag("oms", img_id, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4 (+)",
                     f"trung điểm hông ở {hip_seat} nhưng seat={at.get('seat')}")
            if at.get("belt") == "fastened" and pts:
                sh_vis = any(pt in pts and pts[pt]["x"] != "" and pts[pt]["occluded"] == "0"
                             and pts[pt]["outside"] == "0" for pt in (6, 7))
                if not sh_vis:
                    flag("oms", img_id, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1 (+)",
                         "belt=fastened nhưng cả hai vai 6,7 đều không Visible")
        for cs in cseats:
            cs_seat = cs.get("attributes", {}).get("seat")
            if cs_seat and cs_seat not in person_seats and cs["id"] not in cs_co_person_inside:
                flag("oms", img_id, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1 (+)",
                     f"child_seat ở {cs_seat} không có nhãn person (mở ảnh xác nhận trống hay sót nhãn)")

def tuychon_bai3_vi_tri(L):
    """(+) Điểm ngoài hộp mặt, skeleton nhảy > 10% bề rộng mặt, thứ tự dọc mắt < mũi < miệng."""
    for clip, frs in L["frames"].items():
        ngoai_f, nhay_f, doc_f = [], [], []
        prev_sk = {}
        prev_dao = False
        prev_out = False
        for r in frs:
            f = int(r["frame"])
            fx1, fy1, fx2, fy2 = float(r["face_x1"]), float(r["face_y1"]), float(r["face_x2"]), float(r["face_y2"])
            fw = fx2 - fx1
            fcx, fcy = (fx1 + fx2) / 2, (fy1 + fy2) / 2
            pts = diem_dung_duoc(L, clip, f)
            out_here = any(not (fx1 <= x <= fx2 and fy1 <= y <= fy2) for x, y in pts.values())
            if out_here:
                ngoai_f.append(f)
            is_dao = False
            for l_sk, r_sk in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                lx = [pts[p][0] for p in SKELETON[l_sk] if p in pts]
                rx = [pts[p][0] for p in SKELETON[r_sk] if p in pts]
                if lx and rx and (sum(lx) / len(lx)) >= (sum(rx) / len(rx)):
                    is_dao = True
                    break
            cur_sk = {}
            jumped = False
            for sk, pids in SKELETON.items():
                ps = [pts[p] for p in pids if p in pts]
                if not ps:
                    continue
                cx = sum(p[0] for p in ps) / len(ps)
                cy = sum(p[1] for p in ps) / len(ps)
                cur_sk[sk] = (cx, cy, fcx, fcy)
                if sk in prev_sk and fw > 0 and not out_here and not prev_out and is_dao == prev_dao:
                    px, py, pfcx, pfcy = prev_sk[sk]
                    dx = (cx - px) - (fcx - pfcx)
                    dy = (cy - py) - (fcy - pfcy)
                    if math.hypot(dx, dy) / fw > 0.10:
                        jumped = True
            if jumped:
                nhay_f.append(f)
            prev_sk = cur_sk
            prev_dao = is_dao
            prev_out = out_here
            ymat = [pts[p][1] for p in range(14, 30) if p in pts]
            ymui = [pts[p][1] for p in range(10, 14) if p in pts]
            ymoi = [pts[p][1] for p in range(30, 42) if p in pts]
            if ymat and ymui and ymoi:
                if not (sum(ymat) / len(ymat) < sum(ymui) / len(ymui) < sum(ymoi) / len(ymoi)):
                    doc_f.append(f)
        _gop_khoang_va_co(clip, ngoai_f, "diem_ngoai_hop", "tb", "Bài 3 (+)",
                          lambda s, e: f"có điểm ngoài hộp mặt ({s}-{e})")
        _gop_khoang_va_co(clip, nhay_f, "nhay_diem", "tb", "Bài 3 (+)",
                          lambda s, e: f"skeleton nhảy >10% bề rộng mặt ({s}-{e})")
        _gop_khoang_va_co(clip, doc_f, "thu_tu_doc", "thap", "Bài 3 (+)",
                          lambda s, e: f"thứ tự dọc mắt < mũi < miệng đảo ({s}-{e}); kiểm tra góc ngửa")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
