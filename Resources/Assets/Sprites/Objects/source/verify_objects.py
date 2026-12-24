import os, json
import numpy as np
from PIL import Image
FINAL = "/workspace/qualia_out/objects/final"
man = json.load(open(os.path.join(FINAL, "objects_manifest.json")))
expected = {f["path"]: tuple(f["size"]) for f in man["files"]}
found = []
for dp, dn, fn in os.walk(FINAL):
    for f in fn:
        if f.endswith(".png"):
            found.append(os.path.relpath(os.path.join(dp, f), FINAL))
problems = []
for p in sorted(found):
    im = Image.open(os.path.join(FINAL, p))
    if im.mode != "RGBA":
        problems.append((p, "mode " + im.mode))
    a = np.array(im.convert("RGBA"))[:, :, 3]
    vals = set(np.unique(a).tolist())
    if not vals <= {0, 255}:
        problems.append((p, "alpha values " + str(sorted(vals))))
    if (a == 255).sum() == 0:
        problems.append((p, "empty"))
    if p not in expected:
        problems.append((p, "not in manifest"))
    elif im.size != expected[p]:
        problems.append((p, f"size {im.size} != {expected[p]}"))
    if im.size[0] % 32 or im.size[1] % 32:
        problems.append((p, "not multiple of 32"))
missing = sorted(set(expected) - set(found))
res = {"png_files": len(found), "manifest_entries": len(expected), "missing": missing, "problems": problems,
       "sizes": {}}
for p in found:
    s = "x".join(map(str, Image.open(os.path.join(FINAL, p)).size))
    res["sizes"][s] = res["sizes"].get(s, 0) + 1
print(json.dumps(res, indent=1))
json.dump(res, open("/workspace/qualia_out/objects/previews/objects_verify.json", "w"), indent=1)
