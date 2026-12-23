"""Verification for the staggered singular-tree dense forest revision."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from staggered_place import *
from inner_diff import truth
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sheet = Image.open(os.path.join(ROOT, 'final/outdoor_forest.png')).convert('RGBA')
old = Image.open(os.path.join(ROOT, 'final/archive_v1/outdoor_forest.png')).convert('RGBA')
a = np.array(sheet)
print('sheet size', sheet.size)
print('alpha values', sorted(np.unique(a[:, :, 3]).tolist()))
o = np.array(old)
print('rows 3-8 identical to archived sheet:', bool((a[96:288] == o[96:288]).all()), '| old size', old.size)
full = {(cx, cy) for cx in range(5) for cy in range(5)}
tests = {'rect 3x3 cells': {(x, y) for x in range(3) for y in range(3)},
 'notch BR': full - {(4, 4)}, 'notch BL': full - {(0, 4)}, 'notch TR': full - {(4, 0)}, 'notch TL': full - {(0, 0)},
 'bottom notch': full - {(2, 4)}, 'top notch': full - {(2, 0)}, 'left notch': full - {(0, 2)}, 'right notch': full - {(4, 2)},
 'L': {(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)}, 'step': {(0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)},
 'enclosed hole': full - {(2, 2)}, 'S': {(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (1, 2), (2, 2), (3, 2)}}
for kind in ['broadleaf', 'pine']:
    for tn, cells in tests.items():
        c = Image.new('RGBA', (24 * T, 24 * T), (0, 0, 0, 0))
        place_forest(c, sheet, kind, cells, 5, 5)
        tr = truth(kind, cells, 160, 160, 24 * T)
        d = int((np.abs(np.array(c).astype(int) - np.array(tr).astype(int)).sum(axis=2) > 0).sum())
        print(f'{kind:9s} {tn:16s} differing pixels vs continuous render: {d}')
    # interior self-tiling: 3x3 macro repetitions of the 2x2 block
    blk = kit_piece(sheet, kind, 'interior')
    big = Image.new('RGBA', (192, 192))
    for y in range(3):
        for x in range(3):
            big.paste(blk, (x * 64, y * 64))
    inf = truth(kind, full, 160, 160, 24 * T)
    d = int((np.abs(np.array(big)).astype(int) - np.array(inf).astype(int)[160:352, 160:352]).sum(axis=2).max())
    print(kind, 'interior 3x3 macro-grid max channel diff vs continuous interior:', d)
    # verification render: 3x3 interior repetitions surrounded by edge tiles
    cells = {(x, y) for x in range(3) for y in range(3)}
    c = Image.new('RGBA', (12 * T, 12 * T), (0, 0, 0, 0))
    place_forest(c, sheet, kind, cells, 2, 2)
    v = Image.new('RGBA', c.size, (108, 166, 74, 255)); v.alpha_composite(c)
    v.resize((v.width * 3, v.height * 3), Image.NEAREST).save(os.path.join(ROOT, f'source/verify_surrounded_{kind}.png'))
    cells2 = {(x, y) for x in range(4) for y in range(3)} - {(3, 0), (0, 2)}
    c = Image.new('RGBA', (14 * T, 13 * T), (0, 0, 0, 0))
    place_forest(c, sheet, kind, cells2, 2, 2)
    v = Image.new('RGBA', c.size, (108, 166, 74, 255)); v.alpha_composite(c)
    v.resize((v.width * 3, v.height * 3), Image.NEAREST).save(os.path.join(ROOT, f'source/verify_stepped_{kind}.png'))
