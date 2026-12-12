"""Cut tap regions on a second picture with MobileSAM + shapes (same shape language as tools/b22/hlmask.py).
  python3 tools/twopic/cut.py <spec.py> <image 1600x898> <out.pkl>   spec.py defines SPEC=[(keys, shapes)] and may define extra shapes."""
import sys, os, pickle, numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'b22'))
os.environ.setdefault('WORK', '/home/claude/work/b22')
import hlmask
spec, imgp, out = sys.argv[1:4]
img = np.array(Image.open(imgp).convert('RGB').resize((1600, 898), Image.LANCZOS)); hlmask._IMG = img
_shape = hlmask.shape
def shape(P, s):
    if s[0] == 'white':   # ('white', poly, v_min, s_max): bright, nearly colourless foam/spray inside the polygon
        m = np.zeros((898, 1600), np.uint8); cv2.fillPoly(m, [np.array(s[1], np.int32)], 1)
        hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV); m = (m & (hsv[..., 2] >= s[2]) & (hsv[..., 1] <= s[3])).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); return cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return _shape(P, s)
hlmask.shape = shape
ns = {}; exec(open(spec).read(), ns)
P = hlmask.predictor(img); res = []
for keys, shapes in ns['SPEC']:
    m = hlmask.region(P, shapes); res.append((keys, m)); print(keys, int(m.sum()))
pickle.dump(res, open(out, 'wb'))
# review sheet
tiles = []
for keys, m in res:
    t = (img * 0.45).astype(np.uint8); t[m > 0] = img[m > 0]
    c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(t, c, -1, (255, 40, 40), 3)
    cv2.putText(t, keys, (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 0), 4); tiles.append(cv2.resize(t, (800, 449)))
while len(tiles) % 2: tiles.append(np.zeros_like(tiles[0]))
rows = [np.hstack(tiles[k:k + 2]) for k in range(0, len(tiles), 2)]
Image.fromarray(np.vstack(rows)).save(out.replace('.pkl', '_sheet.jpg'), quality=85)
