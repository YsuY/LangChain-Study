# -*- coding: utf-8 -*-
"""
팀별 COCO export 를 하나로 병합. id / image_id 만 새로 매김.
file_name 전역 정렬 -> image id 1..N, annotation id 1..N 재부여.
"""
import json, sys, shutil, os
from collections import Counter

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ANN = r"C:\Users\Admin\Desktop\1team\COCO\annotations"

# (라벨, 파일경로)
SOURCES = [
    ("team1", os.path.join(ANN, "instances_default.raw5.json")),
    ("team2", os.path.join(ANN, "instances_default_team2.json")),
    ("team3", os.path.join(ANN, "instances_default_team3.json")),
    ("team4", os.path.join(ANN, "instances_default_team4.json")),
]
OUT    = os.path.join(ANN, "instances_default.json")
BACKUP = os.path.join(ANN, "instances_default.prev.json")


def load_docs(path):
    """파일 하나에서 COCO doc 목록을 뽑음.
    - 통짜 JSON 객체(예쁘게 들여쓴 것 포함) -> [doc] 1개
    - JSONL(줄마다 doc) -> doc 여러 개
    """
    raw = open(path, encoding="utf-8").read()
    try:
        obj = json.loads(raw)
        return [obj] if isinstance(obj, dict) else list(obj)
    except json.JSONDecodeError:
        return [json.loads(l) for l in raw.splitlines() if l.strip()]


docs = []          # (label, doc)
for label, path in SOURCES:
    parts = load_docs(path)
    for p in parts:
        docs.append((label, p))
    print(f"{label:6s}: {path}  -> {len(parts)} doc, "
          f"{sum(len(p['images']) for p in parts)} img / {sum(len(p['annotations']) for p in parts)} ann")
print(f"총 {len(docs)} docs\n")

# categories 동일성
cat_ref = json.dumps(docs[0][1]["categories"], sort_keys=True, ensure_ascii=False)
for label, d in docs:
    assert json.dumps(d["categories"], sort_keys=True, ensure_ascii=False) == cat_ref, f"categories differ: {label}"
print("categories 전 doc 동일:", cat_ref)

merged = {
    "licenses": docs[0][1]["licenses"],
    "info": docs[0][1]["info"],
    "categories": docs[0][1]["categories"],
    "images": [],
    "annotations": [],
}

# images: file_name 전역 정렬 후 1..N
all_imgs = [(di, im) for di, (_, d) in enumerate(docs) for im in d["images"]]
all_imgs.sort(key=lambda t: t[1]["file_name"])
names = [im["file_name"] for _, im in all_imgs]
dups = sorted(n for n, c in Counter(names).items() if c > 1)
assert not dups, f"file_name 충돌 (팀 간 같은 이미지 중복 annotation): {dups}"

img_map = {}
for new_id, (di, im) in enumerate(all_imgs, start=1):
    img_map[(di, im["id"])] = new_id
    ni = dict(im); ni["id"] = new_id
    merged["images"].append(ni)

# annotations: (new_image_id, old_ann_id, doc) 정렬 후 1..N
all_anns = []
for di, (_, d) in enumerate(docs):
    for a in d["annotations"]:
        all_anns.append((img_map[(di, a["image_id"])], a["id"], di, a))
all_anns.sort(key=lambda t: (t[0], t[1], t[2]))
for new_id, (nimg, oaid, di, a) in enumerate(all_anns, start=1):
    na = dict(a); na["id"] = new_id; na["image_id"] = nimg
    merged["annotations"].append(na)

# 검증
img_ids = [im["id"] for im in merged["images"]]
ann_ids = [a["id"] for a in merged["annotations"]]
assert img_ids == list(range(1, len(img_ids) + 1))
assert ann_ids == list(range(1, len(ann_ids) + 1))
idset = set(img_ids)
assert all(a["image_id"] in idset for a in merged["annotations"])
assert len(merged["images"]) == sum(len(d["images"]) for _, d in docs)
assert len(merged["annotations"]) == sum(len(d["annotations"]) for _, d in docs)

print(f"\nimages     : {len(merged['images'])}")
print(f"annotations: {len(merged['annotations'])}")
print(f"category별 : {dict(sorted(Counter(a['category_id'] for a in merged['annotations']).items()))}")
print(f"file_name  : {merged['images'][0]['file_name']} .. {merged['images'][-1]['file_name']}")

if os.path.exists(OUT):
    shutil.copy2(OUT, BACKUP)
    print("이전 결과 백업:", BACKUP)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(merged, f, ensure_ascii=False)
print("저장:", OUT)
