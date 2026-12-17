# -*- coding: utf-8 -*-
"""
원본 5줄 파일이 없을 때의 검증:
  - id 무결성 / 참조 무결성
  - JSON의 width/height <-> 실제 JPEG 파일 크기 교차검증
  - bbox / segmentation 이 이미지 경계 안에 있는지
  - bbox <-> segmentation 외접사각형 일치
  - area <-> 폴리곤 실제 면적(shoelace) 비교
의존성: 표준 라이브러리만 (numpy 불필요)
"""
import json, os, struct, sys
from collections import Counter

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

MERGED = r"C:\Users\Admin\Desktop\1team\COCO\annotations\instances_default.json"
IMG_DIR = r"C:\Users\Admin\Desktop\1team\data\images"

ok = True
def check(cond, msg):
    global ok
    print(("  OK  " if cond else " FAIL ") + "| " + msg)
    if not cond:
        ok = False

def jpeg_size(path):
    """JPEG 헤더에서 (width, height) 추출. 표준 라이브러리만 사용."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    n = len(data)
    while i < n:
        if data[i] != 0xFF:
            i += 1
            continue
        # 연속된 FF 패딩 skip
        while i < n and data[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = data[i]; i += 1
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7 or marker == 0x01:
            continue
        if i + 2 > n:
            break
        seg_len = struct.unpack(">H", data[i:i+2])[0]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                      0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            h = struct.unpack(">H", data[i+3:i+5])[0]
            w = struct.unpack(">H", data[i+5:i+7])[0]
            return (w, h)
        i += seg_len
    return None

with open(MERGED, encoding="utf-8") as f:
    m = json.load(f)

imgs = m["images"]
anns = m["annotations"]
cats = m["categories"]
print(f"images={len(imgs)}  annotations={len(anns)}  categories={len(cats)}")

# ---------- 1. id 무결성 ----------
print("\n[1] id / 참조 무결성")
img_ids = [im["id"] for im in imgs]
ann_ids = [a["id"] for a in anns]
check(len(set(img_ids)) == len(img_ids), "image id 중복 없음")
check(len(set(ann_ids)) == len(ann_ids), "annotation id 중복 없음")
check(sorted(img_ids) == list(range(1, len(img_ids)+1)), "image id 1..N 연속")
check(sorted(ann_ids) == list(range(1, len(ann_ids)+1)), "annotation id 1..N 연속")
id2img = {im["id"]: im for im in imgs}
check(all(a["image_id"] in id2img for a in anns), "모든 annotation.image_id 가 실재하는 image (dangling 없음)")
valid_cat = {c["id"] for c in cats}
check(all(a["category_id"] in valid_cat for a in anns), f"모든 category_id ∈ {sorted(valid_cat)}")
check(len({im["file_name"] for im in imgs}) == len(imgs), "file_name 중복 없음")

# ---------- 2. 실제 JPEG 파일과 크기 교차검증 ----------
print("\n[2] JSON width/height  <->  실제 이미지 파일")
missing, size_mismatch, sized = [], [], 0
for im in imgs:
    p = os.path.join(IMG_DIR, im["file_name"])
    if not os.path.exists(p):
        missing.append(im["file_name"]); continue
    wh = jpeg_size(p)
    if wh is None:
        continue
    sized += 1
    if (wh[0], wh[1]) != (im["width"], im["height"]):
        size_mismatch.append((im["file_name"], (im["width"], im["height"]), wh))
check(not missing, f"모든 image 파일이 {IMG_DIR} 에 존재 (없음 {len(missing)}건)")
if missing:
    print("       예:", missing[:10])
check(not size_mismatch, f"JSON 해상도 == 실제 파일 해상도 (검사 {sized}장, 불일치 {len(size_mismatch)}건)")
for fn, js, real in size_mismatch[:10]:
    print(f"       {fn}: json={js} real={real}")

# ---------- 3. bbox 경계/유효성 ----------
print("\n[3] bbox 유효성 (경계 안, 양수 크기)")
EPS = 1.0
bad_size, out_bounds = [], []
for a in anns:
    im = id2img[a["image_id"]]
    W, H = im["width"], im["height"]
    x, y, w, h = a["bbox"]
    if w <= 0 or h <= 0:
        bad_size.append(a["id"])
    if x < -EPS or y < -EPS or x + w > W + EPS or y + h > H + EPS:
        out_bounds.append((a["id"], im["file_name"], [round(v,1) for v in a["bbox"]], (W, H)))
check(not bad_size, f"bbox 폭/높이 > 0 (위반 {len(bad_size)}건)")
check(not out_bounds, f"bbox 가 이미지 경계 안 (위반 {len(out_bounds)}건)  <- image_id 잘못 매핑됐으면 여기서 터짐")
for aid, fn, bb, wh in out_bounds[:15]:
    print(f"       ann {aid} @ {fn} bbox={bb} img={wh}")

# ---------- 4. segmentation 경계 + bbox 와 일치 ----------
print("\n[4] segmentation 폴리곤 <-> 경계 / bbox")
seg_out, seg_bbox_mismatch = [], []
def shoelace(xs, ys):
    s = 0.0
    n = len(xs)
    for i in range(n):
        j = (i + 1) % n
        s += xs[i]*ys[j] - xs[j]*ys[i]
    return abs(s) / 2.0

area_rows = []
for a in anns:
    seg = a.get("segmentation")
    if not isinstance(seg, list) or not seg or not isinstance(seg[0], list):
        continue  # RLE 등은 skip
    im = id2img[a["image_id"]]
    W, H = im["width"], im["height"]
    allx, ally, poly_area = [], [], 0.0
    for poly in seg:
        xs = poly[0::2]; ys = poly[1::2]
        allx += xs; ally += ys
        poly_area += shoelace(xs, ys)
    if min(allx) < -EPS or min(ally) < -EPS or max(allx) > W + EPS or max(ally) > H + EPS:
        seg_out.append((a["id"], im["file_name"]))
    bx, by, bw, bh = a["bbox"]
    # 폴리곤 외접사각형이 bbox 와 맞는지 (2px 허용)
    if (abs(min(allx) - bx) > 2 or abs(min(ally) - by) > 2 or
        abs(max(allx) - (bx + bw)) > 2 or abs(max(ally) - (by + bh)) > 2):
        seg_bbox_mismatch.append((a["id"], im["file_name"],
                                  [round(min(allx),1), round(min(ally),1), round(max(allx)-min(allx),1), round(max(ally)-min(ally),1)],
                                  [round(v,1) for v in a["bbox"]]))
    area_rows.append((a["id"], a.get("area", 0.0), poly_area))

check(not seg_out, f"segmentation 좌표가 이미지 경계 안 (위반 {len(seg_out)}건)")
for aid, fn in seg_out[:15]:
    print(f"       ann {aid} @ {fn}")
check(not seg_bbox_mismatch, f"bbox == segmentation 외접사각형 (불일치 {len(seg_bbox_mismatch)}건)")
for aid, fn, sb, bb in seg_bbox_mismatch[:15]:
    print(f"       ann {aid} @ {fn} seg_bbox={sb} bbox={bb}")

# ---------- 5. area vs 폴리곤 실제 면적 ----------
print("\n[5] area 필드 <-> 폴리곤 shoelace 면적 (5% 초과 차이만 표시)")
area_bad = [(aid, af, pa) for aid, af, pa in area_rows
            if pa > 0 and abs(af - pa) / pa > 0.05]
check(not area_bad, f"area 값이 폴리곤 실제 면적과 5% 이내 (초과 {len(area_bad)}건)")
for aid, af, pa in area_bad[:15]:
    print(f"       ann {aid}: area={af:.1f}  polygon={pa:.1f}  diff={100*abs(af-pa)/pa:.1f}%")

# ---------- 6. 분포 요약 ----------
print("\n[6] 분포 요약 (참고용)")
per_img = Counter(a["image_id"] for a in anns)
zero = [id2img[i]["file_name"] for i in img_ids if per_img[i] == 0]
print(f"     category 별 annotation 수: {dict(sorted(Counter(a['category_id'] for a in anns).items()))}")
print(f"     이미지당 annotation: min={min(per_img.values())} max={max(per_img.values())} avg={len(anns)/len(imgs):.2f}")
print(f"     annotation 0개인 이미지: {len(zero)}장" + (f" -> {zero[:10]}" if zero else ""))
print(f"     iscrowd=1 개수: {sum(1 for a in anns if a.get('iscrowd'))}")

print("\n" + "=" * 55)
print("결과:", "전부 통과 — 합친 JSON 내부 정합성 이상 없음" if ok else "FAIL 항목 있음 (위 참고)")
print("=" * 55)
