"""방구석 손글씨 — 서재용 크기 보정본 만들기.

원본 폰트(fonts/bang-handwriting-original.ttf, 315tools 손글씨 폰트 메이커로 만든 것)는
  · 한글 음절이 한 칸(upem 1000, advance 800)의 약 36% 크기로 그려져 있고 자간도 0.8em 그대로라
  · 그대로 적용하면 한글 글씨가 너무 작고 크게 벌어지며
  · 숫자(높이 ~0.56em)·영문 대문자(~0.57em)·소문자(x-height ~0.22em)·문장부호·기호는 보통 글꼴 비율로
    그려져 있어, 한글만 키우면(2.5배) 숫자·영문이 한글보다 훨씬 작아 보인다.
그래서 원본에 들어 있는 **모든 글리프**(한글 2,350자 + 숫자·영문·문장부호·기호 88자 + 빈칸 3자)를
한글 크기에 맞춰 보정해 서재용 사본(fonts/bang-handwriting.ttf)을 만든다.

보정 방식 (upem 1000, 베이스라인 y=0)
  한글 음절 U+AC00–D7A3   ×2.5   자간 860(0.86em)   잉크의 세로 중심을 베이스라인 위 0.40em에
  숫자 0–9                ×1.30  자간도 같은 배율   베이스라인 유지 → 높이 ~0.73em, 윗선 ~0.85em(한글 윗선과 나란히)
  영문 대문자 A–Z          ×1.25  자간도 같은 배율   베이스라인 유지 → 높이 ~0.72em
  영문 소문자 a–z          ×1.50  자간도 같은 배율   베이스라인 유지 → x-height ~0.33em, 올라간 글자 ~0.63em, 내려간 글자 ~–0.29em
  가운데 기호 - · …        ×1.25  자간도 같은 배율   잉크의 세로 중심을 한글과 같은 0.40em에
  따옴표 ‘ ’ “ ”          ×1.25  자간도 같은 배율   윗선을 한글 윗선(0.86em)에 맞추고 아래로 내림
  괄호 ( ) [ ]            ×1.40  자간도 같은 배율   잉크의 세로 중심을 한글과 같은 0.40em에
  그 밖의 문장부호·기호     ×1.25  자간도 같은 배율   베이스라인 유지 (! ? : # $ % & @ . _ ★ ♥)
  빈칸  U+0020 · U+00A0    자간 300(0.30em) — 한글 단어 사이가 너무 좁지 않게 (보통 명조와 비슷)
        U+3000              자간 860 — 한글 한 칸과 같게

원본에 없는 글자(— / , 등)는 폰트에 넣지 않는다 — 브라우저가 다음 글꼴(고운 바탕·프리텐다드)로 넘긴다.
원본 글리프는 모두 단순 외곽선(복합 글리프 없음)이라 좌표를 직접 옮긴다.

사용법:
  cd repos/booknook
  python3 tools/normalize-bang-font.py fonts/bang-handwriting-original.ttf fonts/bang-handwriting.ttf
"""
import sys
from fontTools.ttLib import TTFont

SRC = sys.argv[1] if len(sys.argv) > 1 else 'fonts/bang-handwriting-original.ttf'
DST = sys.argv[2] if len(sys.argv) > 2 else 'fonts/bang-handwriting.ttf'

# --- 한글 ---
HG_SCALE = 2.5        # 한글 외곽선 배율
HG_ADV = 860          # 한글 자간 (0.86em)
VCENTER = 400         # 글리프 잉크의 세로 중심 (베이스라인 위 0.40em)

# --- 숫자·영문·기호 ---
DIGIT_SCALE = 1.30
UPPER_SCALE = 1.25
LOWER_SCALE = 1.50
SYMBOL_SCALE = 1.25
BRACKET_SCALE = 1.40
QUOTE_TOP = 860       # 따옴표 윗선 (한글 윗선 ~0.85em과 나란히)
SPACE_ADV = 300       # U+0020 · U+00A0 자간 (0.30em)

MID_SYMBOLS = {0x002D, 0x00B7, 0x2026}              # - · …
QUOTES = {0x2018, 0x2019, 0x201C, 0x201D}           # ‘ ’ “ ”
BRACKETS = {0x0028, 0x0029, 0x005B, 0x005D}         # ( ) [ ]


def plan(cp, adv):
    """코드포인트별 (배율, 새 자간, 가로 이동, 세로 이동)을 정한다.
    가로 이동은 원점(0)을 그대로 두어 베이스라인·왼쪽 사이드베어링을 자연스럽게 유지한다."""
    if 0xAC00 <= cp <= 0xD7A3:
        return 'hangul', HG_SCALE, HG_ADV, None, None
    if 0x30 <= cp <= 0x39:
        return 'digit', DIGIT_SCALE, round(adv * DIGIT_SCALE), 0.0, 0.0
    if 0x41 <= cp <= 0x5A:
        return 'upper', UPPER_SCALE, round(adv * UPPER_SCALE), 0.0, 0.0
    if 0x61 <= cp <= 0x7A:
        return 'lower', LOWER_SCALE, round(adv * LOWER_SCALE), 0.0, 0.0
    if cp in MID_SYMBOLS:
        return 'mid', SYMBOL_SCALE, round(adv * SYMBOL_SCALE), 0.0, 'center'
    if cp in QUOTES:
        return 'quote', SYMBOL_SCALE, round(adv * SYMBOL_SCALE), 0.0, 'top'
    if cp in BRACKETS:
        return 'bracket', BRACKET_SCALE, round(adv * BRACKET_SCALE), 0.0, 'center'
    return 'symbol', SYMBOL_SCALE, round(adv * SYMBOL_SCALE), 0.0, 0.0


f = TTFont(SRC)
cmap = f.getBestCmap()
glyf = f['glyf']
hmtx = f['hmtx']
counts = {}
done = set()

for cp in sorted(cmap):
    name = cmap[cp]
    if name in done:
        continue
    done.add(name)
    g = glyf[name]
    adv, _ = hmtx[name]

    # 빈칸 — 외곽선은 없고 자간만 새 크기에 맞춘다
    if cp in (0x0020, 0x00A0):
        hmtx[name] = (SPACE_ADV, 0)
        counts['space'] = counts.get('space', 0) + 1
        continue
    if cp == 0x3000:
        hmtx[name] = (HG_ADV, 0)
        counts['space'] = counts.get('space', 0) + 1
        continue
    if g.numberOfContours == 0:
        continue
    if g.isComposite():
        raise SystemExit('복합 글리프는 지원하지 않아요: %s (U+%04X)' % (name, cp))

    g.recalcBounds(glyf)
    x0, x1, y0, y1 = g.xMin, g.xMax, g.yMin, g.yMax
    kind, S, new_adv, dx, vmode = plan(cp, adv)

    if kind == 'hangul':
        # 한글: 글자를 새 자간 가운데로, 잉크의 세로 중심을 VCENTER에
        dx = new_adv / 2.0 - S * (x0 + x1) / 2.0
        dy = VCENTER - S * (y0 + y1) / 2.0
    elif vmode == 'center':
        dy = VCENTER - S * (y0 + y1) / 2.0
    elif vmode == 'top':
        dy = QUOTE_TOP - S * y1
    else:
        dy = 0.0

    coords = g.coordinates
    for i in range(len(coords)):
        x, y = coords[i]
        coords[i] = (int(round(x * S + dx)), int(round(y * S + dy)))
    g.recalcBounds(glyf)
    hmtx[name] = (new_adv, g.xMin)
    counts[kind] = counts.get(kind, 0) + 1

# OS/2의 소문자 x-height · 대문자 높이도 보정 배율에 맞춘다
os2 = f['OS/2']
os2.sxHeight = int(round(os2.sxHeight * LOWER_SCALE))
os2.sCapHeight = int(round(os2.sCapHeight * UPPER_SCALE))

f.save(DST)
print('normalized', sum(counts.values()), 'glyphs ->', DST)
print(' ', ', '.join('%s %d' % (k, counts[k]) for k in sorted(counts)))
