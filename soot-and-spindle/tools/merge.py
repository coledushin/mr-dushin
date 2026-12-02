"""Write the ART table into soot-and-spindle.html from meta.json and the exported .webp files."""
import json, os, re, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
meta = json.load(open(os.path.join(HERE, "meta.json")))
# detail crops reuse their parent's credit, with their own alt text and focus
DERIVED = {
  "s7":  ("s3",  "Carding, drawing and roving (detail)", "A girl bends to gather bobbins beside the machines while a young woman carries a can of cotton.", "35% 60%"),
  "s8":  ("s2",  "Manchester from Kersal Moor (detail)", "Mill chimneys and smoke rise over the rooftops of a crowded industrial city.", "50% 50%"),
  "s4b": ("s4",  "Power loom weaving (detail)", "Women stand at rows of power looms, minding the cloth as it is woven.", "50% 50%"),
  "s15d":("s15", "Rain, Steam and Speed (detail)", "A dark steam engine speeds over a bridge through rain and mist.", "50% 50%"),
  "p3full": ("p3", "The Collier", "A coal miner walks past a pithead, where a steam engine pulls coal wagons along a track.", "50% 50%"),
}
art = {}
def sizes(key):
    ws = sorted(int(re.search(r"-(\d+)\.webp$", f).group(1)) for f in glob.glob(os.path.join(ROOT, f"{key}-*.webp")))
    if not ws: return None
    im = Image.open(os.path.join(ROOT, f"{key}-{ws[-1]}.webp"))
    return ws, round(im.width / im.height, 4)
for key in list(meta) + list(DERIVED):
    s = sizes(key)
    if not s: continue
    if key in DERIVED:
        parent, title, alt, pos = DERIVED[key]
        a = dict(meta[parent]); a.update(title=title, alt=alt, pos=pos); a.pop("note", None)
        if parent in meta and "note" in meta[parent]: a["note"] = meta[parent]["note"]
    else:
        a = dict(meta[key])
    a["file"], a["w"], a["ratio"] = key, s[0], s[1]
    art[key] = a
html_path = os.path.join(os.path.dirname(ROOT), "soot-and-spindle.html")
html = open(html_path).read()
html = re.sub(r"const ART = \{.*?\};\n", lambda m: "const ART = " + json.dumps(art, ensure_ascii=False, indent=0).replace("\n", "") + ";\n", html, count=1, flags=re.S)
open(html_path, "w").write(html)
print(len(art), "pictures:", " ".join(art))
