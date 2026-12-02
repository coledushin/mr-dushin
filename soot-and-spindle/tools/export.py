"""Make the site's image files from the original Commons downloads.
Run:  python3 -I soot-and-spindle/tools/export.py
Reads soot-and-spindle/originals/, writes soot-and-spindle/*.webp and prints
the width list and aspect ratio for each picture (copied into ART in the page).
Crop boxes are fractions of the original (left, top, right, bottom)."""
import json, os, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ORIG = os.path.join(ROOT, "originals")

# key: (original, kind, crop or None)
JOBS = {
    "t1":     ("t1",     "banner",   (0, .30, 1, .715)),
    "p1":     ("p1",     "portrait", (.185, .472, .38, .802)),
    "p2":     ("s3",     "portrait", (.02, .68, .255, .97)),
    "p3":     ("p3",     "portrait", (.315, .12, .585, .62)),
    "p4":     ("p4",     "portrait", (.452, .17, .826, .855)),
    "p5":     ("p5",     "portrait", (.04, .04, .96, .87)),
    "p6":     ("p6",     "portrait", (.245, .055, .685, .45)),
    "s1":     ("s1",     "plate",    None),
    "s2":     ("s2",     "plate",    None),
    "s3":     ("s3",     "plate",    None),
    "s4":     ("s4",     "plate",    None),
    "s5":     ("s5",     "plate",    None),
    "s6":     ("s6",     "plate",    None),
    "s7":     ("s3",     "plate",    (0, .42, .5, 1)),
    "s8":     ("s2",     "plate",    (.40, .18, .92, .62)),
    "s10":    ("s10",    "plate",    None),
    "s11":    ("s11",    "plate",    None),
    "s12":    ("s12",    "plate",    None),
    "s13":    ("s13",    "plate",    None),
    "s14":    ("s14",    "plate",    None),
    "s15":    ("s15",    "plate",    None),
    "s15d":   ("s15",    "plate",    (.40, .38, .86, .86)),
    "s16":    ("s16",    "plate",    (.015, .015, .985, .885)),
    "s17":    ("s17",    "plate",    (.07, .2, .93, 1)),
    "s4b":    ("s4",     "plate",    (.30, .20, .95, .98)),
    "p3full": ("p3",     "plate",    None),
    "will":   ("murton", "plate",    None),
    "longer": ("carding","plate",    None),
}
WIDTHS = {"banner": [800, 1600, 2400, 3200], "plate": [800, 1600, 3200], "portrait": [300, 600, 1200]}
MIN_LONG = {"banner": 2400, "plate": 2000, "portrait": 900}  # portrait: crop height

def find(name):
    for ext in (".jpg", ".jpeg", ".png", ".tif"):
        p = os.path.join(ORIG, name + ext)
        if os.path.exists(p): return p
    return None

out, problems = {}, []
only = set(sys.argv[1:])
for key, (src, kind, crop) in JOBS.items():
    if only and key not in only: continue
    path = find(src)
    if not path: problems.append(f"{key}: original {src} missing"); continue
    im = Image.open(path).convert("RGB")
    W, H = im.size
    if crop:
        im = im.crop((round(crop[0]*W), round(crop[1]*H), round(crop[2]*W), round(crop[3]*H)))
    w, h = im.size
    size_check = h if kind == "portrait" else max(w, h)
    if size_check < MIN_LONG[kind]: problems.append(f"{key}: {w}x{h} below {MIN_LONG[kind]}")
    made = []
    for target in WIDTHS[kind]:
        if kind == "portrait":   # portraits are sized by height
            th = min(target, h); tw = round(w * th / h)
        else:
            tw = min(target, w); th = round(h * tw / w)
        if made and tw <= made[-1]: continue
        im.resize((tw, th), Image.LANCZOS).save(os.path.join(ROOT, f"{key}-{tw}.webp"), "WEBP", quality=82, method=6)
        made.append(tw)
    out[key] = {"w": made, "ratio": round(w / h, 4), "crop_px": [w, h]}
    print(key, kind, f"{w}x{h}", made)
print(json.dumps({k: {"w": v["w"], "ratio": v["ratio"]} for k, v in out.items()}))
for p in problems: print("PROBLEM", p)
