# -*- coding: utf-8 -*-
"""
instances_default.raw5.json (원본 5줄) <-> instances_default.json (합친 파일)
왕복 동등성 검증. id/image_id 재매핑을 제외하면 완전히 동일해야 함.
"""
import json, sys
from collections import Counter

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ANN = r"C:\Users\Admin\Desktop\1team\COCO\annotations"
SOURCES = [
    ("team1", ANN + r"\instances_default.raw5.json"),
    ("team2", ANN + r"\instances_default_team2.json"),
    ("team3", ANN + r"\instances_default_team3.json"),
    ("team4", ANN + r"\instances_default_team4.json"),
]
MERGED = ANN + r"\instances_default.json"


def load_docs(path):
    raw = open(path, encoding="utf-8").read()
    try:
        obj = json.loads(raw)
        return [obj] if isinstance(obj, dict) else list(obj)
    except json.JSONDecodeError:
        return [json.loads(l) for l in raw.splitlines() if l.strip()]


docs = []
for label, path in SOURCES:
    docs += load_docs(path)
with open(MERGED, encoding="utf-8") as f:
    m = json.load(f)

print(f"검증 대상: 원본 {len(docs)} docs ({', '.join(l for l,_ in SOURCES)})  ->  merged 1")
ok = True
def check(cond, msg):
    global ok
    print(("  OK  " if cond else " FAIL ") + "| " + msg)
    if not cond:
        ok = False

# ---------- 1. 기본 카운트 ----------
raw_imgs = sum(len(d["images"]) for d in docs)
raw_anns = sum(len(d["annotations"]) for d in docs)
print("\n[1] 개수")
check(len(m["images"]) == raw_imgs, f"images: 원본합 {raw_imgs} == 합친거 {len(m['images'])}")
check(len(m["annotations"]) == raw_anns, f"annotations: 원본합 {raw_anns} == 합친거 {len(m['annotations'])}")

# ---------- 2. id 무결성 ----------
print("\n[2] id 무결성")
img_ids = [im["id"] for im in m["images"]]
ann_ids = [a["id"] for a in m["annotations"]]
check(len(set(img_ids)) == len(img_ids), "image id 중복 없음")
check(len(set(ann_ids)) == len(ann_ids), "annotation id 중복 없음")
check(sorted(img_ids) == list(range(1, len(img_ids)+1)), "image id 가 1..N 연속")
check(sorted(ann_ids) == list(range(1, len(ann_ids)+1)), "annotation id 가 1..N 연속")
img_id_set = set(img_ids)
check(all(a["image_id"] in img_id_set for a in m["annotations"]), "모든 annotation.image_id 가 존재하는 image 를 가리킴 (dangling 없음)")

# ---------- 3. categories 원본과 동일 ----------
print("\n[3] categories")
raw_cat = json.dumps(docs[0]["categories"], sort_keys=True, ensure_ascii=False)
all_same = all(json.dumps(d["categories"], sort_keys=True, ensure_ascii=False) == raw_cat for d in docs)
check(all_same, "원본 5개의 categories 가 서로 동일")
check(json.dumps(m["categories"], sort_keys=True, ensure_ascii=False) == raw_cat, "합친 categories 가 원본과 동일")

# ---------- 4. 이미지 메타데이터 왕복 (file_name 기준) ----------
print("\n[4] 이미지 메타데이터 (file_name 기준 왕복)")
def img_key(im):  # id 제외한 나머지 필드 전부
    return json.dumps({k: v for k, v in im.items() if k != "id"}, sort_keys=True, ensure_ascii=False)

raw_img_by_name = {}
dup_name = False
for d in docs:
    for im in d["images"]:
        if im["file_name"] in raw_img_by_name:
            dup_name = True
        raw_img_by_name[im["file_name"]] = img_key(im)
merged_img_by_name = {im["file_name"]: img_key(im) for im in m["images"]}

check(not dup_name, "원본 전체에서 file_name 중복 없음")
check(set(raw_img_by_name) == set(merged_img_by_name), "file_name 집합 완전 일치")
mismatch = [n for n in raw_img_by_name if raw_img_by_name[n] != merged_img_by_name.get(n)]
check(not mismatch, f"width/height/license 등 이미지 필드 전부 일치 (불일치 {len(mismatch)}건)")
if mismatch:
    for n in mismatch[:5]:
        print("      ", n, "\n        raw   :", raw_img_by_name[n], "\n        merged:", merged_img_by_name[n])

# ---------- 5. annotation 내용 왕복 (핵심) ----------
# id, image_id 를 뺀 나머지(bbox/segmentation/area/category_id/iscrowd/attributes)를
# "이 annotation 이 붙은 이미지의 file_name" 과 묶어서 multiset 비교.
print("\n[5] annotation 내용 왕복 (id/image_id 제외, file_name 으로 재연결)")
def ann_payload(a):
    return json.dumps({k: v for k, v in a.items() if k not in ("id", "image_id")},
                      sort_keys=True, ensure_ascii=False)

raw_ann_ms = Counter()
for d in docs:
    id2name = {im["id"]: im["file_name"] for im in d["images"]}
    for a in d["annotations"]:
        raw_ann_ms[(id2name[a["image_id"]], ann_payload(a))] += 1

mid2name = {im["id"]: im["file_name"] for im in m["images"]}
merged_ann_ms = Counter()
for a in m["annotations"]:
    merged_ann_ms[(mid2name[a["image_id"]], ann_payload(a))] += 1

check(raw_ann_ms == merged_ann_ms,
      "(file_name + bbox + segmentation + area + category_id + iscrowd + attributes) 멀티셋 완전 일치")
if raw_ann_ms != merged_ann_ms:
    only_raw = raw_ann_ms - merged_ann_ms
    only_merged = merged_ann_ms - raw_ann_ms
    print(f"      원본에만 있음: {sum(only_raw.values())}건, 합친거에만 있음: {sum(only_merged.values())}건")
    for (name, payload), c in list(only_raw.items())[:3]:
        print("      [raw only]", name, payload[:200])
    for (name, payload), c in list(only_merged.items())[:3]:
        print("      [merged only]", name, payload[:200])

# ---------- 6. 이미지별 annotation 개수 분포 ----------
print("\n[6] 이미지별 annotation 개수 분포")
raw_count_by_name = Counter()
for d in docs:
    id2name = {im["id"]: im["file_name"] for im in d["images"]}
    for a in d["annotations"]:
        raw_count_by_name[id2name[a["image_id"]]] += 1
merged_count_by_name = Counter()
for a in m["annotations"]:
    merged_count_by_name[mid2name[a["image_id"]]] += 1
check(raw_count_by_name == merged_count_by_name, "각 file_name 에 붙은 annotation 개수가 원본과 동일")

# ---------- 7. category 별 총계 ----------
print("\n[7] category 별 annotation 총계")
raw_cat_cnt = Counter()
for d in docs:
    raw_cat_cnt.update(a["category_id"] for a in d["annotations"])
merged_cat_cnt = Counter(a["category_id"] for a in m["annotations"])
check(raw_cat_cnt == merged_cat_cnt, f"원본 {dict(sorted(raw_cat_cnt.items()))} == 합친거 {dict(sorted(merged_cat_cnt.items()))}")

print("\n" + ("=" * 50))
print("최종 결과:", "전부 통과 — 합치기 무손실 확인" if ok else "실패 항목 있음 (위 FAIL 참고)")
print("=" * 50)
