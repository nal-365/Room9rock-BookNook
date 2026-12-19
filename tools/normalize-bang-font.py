"""방구석 손글씨 — 서재용 크기 보정본 만들기.
원본 폰트의 한글 글자는 한 칸(upem 1000, advance 800)의 약 36% 크기로 그려져 있고
자간(advance)이 0.8em 그대로라, 그대로 적용하면 글씨가 너무 작고 자간이 크게 벌어진다.
→ 한글 글자 외곽선을 2.5배로 키우고, 자간을 0.86em(860)으로 맞추고, 베이스라인을 보통
   명조와 같은 높이에 놓는다. 영문·기호는 그대로 둔다(서재에서는 unicode-range로 한글만 사용).
"""
import sys
from fontTools.ttLib import TTFont

SRC = sys.argv[1] if len(sys.argv) > 1 else 'fonts/bang-handwriting-original.ttf'
DST = sys.argv[2] if len(sys.argv) > 2 else 'fonts/bang-handwriting.ttf'
S = 2.5          # 글자 크기 배율
ADV = 860        # 새 자간(1000 upem 기준 0.86em)
VCENTER = 400    # 글자 잉크의 세로 중심(베이스라인 위 0.40em)

f = TTFont(SRC)
cmap = f.getBestCmap()
glyf = f['glyf']
hmtx = f['hmtx']
targets = [cmap[c] for c in range(0xAC00, 0xD7A4) if c in cmap]
seen = set()
n = 0
for name in targets:
    if name in seen:
        continue
    seen.add(name)
    g = glyf[name]
    if g.numberOfContours == 0:
        continue
    g.recalcBounds(glyf)
    x0, x1, y0, y1 = g.xMin, g.xMax, g.yMin, g.yMax
    dx = ADV / 2.0 - S * (x0 + x1) / 2.0
    dy = VCENTER - S * (y0 + y1) / 2.0
    if g.isComposite():
        # 구성 요소 이동(간단히 컴포넌트 오프셋만 보정)
        for comp in g.components:
            comp.x = int(round(comp.x * S + dx))
            comp.y = int(round(comp.y * S + dy))
        # 복합 글자는 스케일을 직접 못 하므로 경고만
        print('composite skipped scale:', name)
        continue
    coords = g.coordinates
    for i in range(len(coords)):
        x, y = coords[i]
        coords[i] = (int(round(x * S + dx)), int(round(y * S + dy)))
    g.recalcBounds(glyf)
    aw, lsb = hmtx[name]
    hmtx[name] = (ADV, g.xMin)
    n += 1
f.save(DST)
print('normalized', n, 'glyphs ->', DST)
