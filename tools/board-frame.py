# Flow가 그린 체스판 그림에서 앱에 쓸 테두리만 오려 내요.
#   python3 tools/board-frame.py <그림> <내보낼.webp> [크기=900]
# 1) 바깥 흰 바탕을 투명하게  2) 가운데 8×8 칸의 정확한 위치를 찾아서(밝은 칸·어두운 칸이 번갈아 8번 나오는 곳)
# 3) 칸 자리를 투명하게 비운 테두리 그림과, CSS border-image에 쓸 자르기 값·칸 색을 JSON으로 알려 줘요.
import sys, json
import numpy as np
from PIL import Image, ImageDraw

src, out = sys.argv[1], sys.argv[2]
SIZE = int(sys.argv[3]) if len(sys.argv) > 3 else 900

im = Image.open(src).convert('RGB')
W, H = im.size
# 1) 바깥 흰 바탕: 가장자리에서 흰색으로 이어진 곳만 지워요(테두리 안쪽 흰색은 그대로)
key = (255, 0, 255)
fill = im.copy()
for x in range(0, W, 16):
    for y in (0, H - 1):
        if sum(fill.getpixel((x, y))) > 700: ImageDraw.floodfill(fill, (x, y), key, thresh=38)
for y in range(0, H, 16):
    for x in (0, W - 1):
        if sum(fill.getpixel((x, y))) > 700: ImageDraw.floodfill(fill, (x, y), key, thresh=38)
a = np.array(fill)
bg = (a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255)
rgb = np.array(im).astype(int)

# 2) 칸 색 두 가지: 가운데 영역을 두 무리로 나눠요
c = rgb[int(H*.35):int(H*.65), int(W*.35):int(W*.65)].reshape(-1, 3)
lum = c.sum(1)
lo, hi = c[lum < np.median(lum)].mean(0), c[lum >= np.median(lum)].mean(0)
for _ in range(8):
    dl, dh = ((c - lo)**2).sum(1), ((c - hi)**2).sum(1)
    lo, hi = c[dl < dh].mean(0), c[dl >= dh].mean(0)

def edges(line):
    """한 줄에서 밝은/어두운 칸이 번갈아 나오는 구간의 시작과 끝"""
    k_ = np.ones(9) / 9  # 무늬가 있는 칸도 한 색으로 보이게 살짝 흐리게
    line = np.stack([np.convolve(line[:, i], k_, mode='same') for i in range(3)], 1)
    dl, dh = np.sqrt(((line - lo)**2).sum(1)), np.sqrt(((line - hi)**2).sum(1))
    cls = np.where(np.minimum(dl, dh) > 60, 0, np.where(dl < dh, 1, 2))
    segs = []  # [종류, 시작, 끝]
    for i, v in enumerate(cls):
        if segs and segs[-1][0] == v: segs[-1][2] = i
        else: segs.append([v, i, i])
    # 짧은 '그 밖' 구간(칸 사이 선, 무늬)은 앞 칸에 붙여요
    m = []
    for s in segs:
        if s[0] == 0 and s[2] - s[1] < 10 and m: m[-1][2] = s[2]; continue
        if m and m[-1][0] == s[0]: m[-1][2] = s[2]; continue
        m.append(s)
    cells = [s for s in m if s[0]]
    if len(cells) < 6: return None
    mid = len(line) / 2
    L = [s[2] - s[1] + 1 for s in cells]
    k = min(range(len(cells)), key=lambda i: abs((cells[i][1] + cells[i][2]) / 2 - mid))
    cw = np.median(L[max(0, k-2):k+3])
    ok = lambda i: 0.6*cw < L[i] < 1.45*cw
    a_, b_ = k, k
    while a_ > 0 and ok(a_-1) and cells[a_-1][0] != cells[a_][0]: a_ -= 1
    while b_ < len(cells)-1 and ok(b_+1) and cells[b_+1][0] != cells[b_][0]: b_ += 1
    if b_ - a_ + 1 != 8: return None
    return cells[a_][1], cells[b_][2] + 1

def scan(rows):
    r = [e for e in rows if e]
    return (int(np.median([e[0] for e in r])), int(np.median([e[1] for e in r])), len(r)) if r else None

ys = np.linspace(H*.3, H*.7, 41).astype(int)
xs = np.linspace(W*.3, W*.7, 41).astype(int)
hx = scan([edges(rgb[y]) for y in ys])
vy = scan([edges(rgb[:, x]) for x in xs])
if not hx or not vy: sys.exit('칸을 찾지 못했어요')
x0, x1, nx = hx; y0, y1, ny = vy

# 3) 바깥 테두리까지 자르고, 칸 자리는 투명하게
alpha = np.where(bg, 0, 255).astype(np.uint8)
# 바깥 끝은 그림이 어느 정도 이어지는 줄까지만(구석의 작은 'AI' 표시 같은 건 버려요)
colc, rowc = (alpha > 0).sum(0), (alpha > 0).sum(1)
xs_, ys_ = np.where(colc > H * .04)[0], np.where(rowc > W * .04)[0]
bx0, by0, bx1, by1 = xs_.min(), ys_.min(), xs_.max() + 1, ys_.max() + 1
alpha[y0+1:y1-1, x0+1:x1-1] = 0
rgba = np.dstack([np.array(im), alpha])[by0:by1, bx0:bx1]
img = Image.fromarray(rgba, 'RGBA')
s = SIZE / max(img.size)
img = img.resize((round(img.width*s), round(img.height*s)), Image.LANCZOS)
img.save(out, 'WEBP', quality=86)
sl = [round((y0-by0)*s), round((bx1-x1)*s), round((by1-y1)*s), round((x0-bx0)*s)]  # 위 오른쪽 아래 왼쪽
inner = ((x1-x0)+(y1-y0))/2*s
print(json.dumps({'file': out, 'size': img.size, 'slice': sl, 'inner': round(inner),
                  'ratio': round(sum(sl)/4/inner, 4), 'square': round((x1-x0)/(y1-y0), 3), 'rows': [nx, ny],
                  'light': '#%02x%02x%02x' % tuple(int(v) for v in hi), 'dark': '#%02x%02x%02x' % tuple(int(v) for v in lo)}, ensure_ascii=False))
