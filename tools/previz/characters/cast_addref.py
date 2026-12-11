"""put the character-sheet reference tiles under the face shots of a cast check sheet"""
import sys
from PIL import Image, ImageDraw
REF = '/home/claude/work/cast/refs/'
T = {'ana': [(1, 0), (1, 1)], 'joao': [(2, 0), (2, 1), (2, 2)], 'marta': [(3, 0), (3, 1), (3, 2)], 'tiago': [(4, 0), (4, 1), (4, 2)],
     'sofia': [(5, 0), (5, 1)], 'duarte': [(5, 2), (5, 3)], 'ines': [(6, 0), (6, 1)], 'bruno': [(6, 2), (6, 3)], 'rita': [(0, 1), (0, 2)]}
CROP = {'graca': ('landlady.png', [(1050, 140, 1620, 710), (1800, 140, 2370, 710), (330, 80, 600, 1450)]),
        'mae': ('mum.png', [(1000, 90, 1600, 690), (1800, 90, 2400, 690), (280, 60, 600, 1450)])}
name, sheet = sys.argv[1], sys.argv[2]
S = Image.open(sheet).convert('RGB')
tiles = []
if name in T:
    sh = Image.open(REF + 'sheet4.jpg').convert('RGB')
    tiles = [sh.crop((c * 300, r * 300, c * 300 + 300, r * 300 + 300)) for r, c in T[name]]
elif name in CROP:
    f, boxes = CROP[name]; im = Image.open(REF + f).convert('RGB'); tiles = [im.crop(b) for b in boxes]
x = 840
for t in tiles:
    t.thumbnail((420, 440)); S.paste(t, (x, 455)); x += t.width + 4
ImageDraw.Draw(S).text((846, 880), 'reference', fill=(60, 50, 40))
S.save(sheet)
