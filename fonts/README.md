# fonts/ — 글꼴 설정에 쓰는 폰트

- `bang-handwriting.ttf` — 사용자가 만든 **방구석 손글씨**(2026-12-19). `index.html`의 `@font-face`
  (`font-family:"BangHandwriting"`)가 쓰는 서재용 사본이다.
- `bang-handwriting-original.ttf` — 업로드한 원본 그대로(무손질, 534,148 bytes).

## 원본과 사본이 다른 이유

원본은 한글 글자가 한 칸(upem 1000, advance 800)의 약 37% 크기로 그려져 있고 자간도 0.8em 그대로라
그대로 적용하면 서재 글씨가 모두 너무 작게 보인다. 그래서 `tools/normalize-bang-font.py`로
한글 음절(2,350자)만 다음처럼 보정했다. 영문·기호는 손대지 않았다.

- 글자 외곽선 2.5배 (보통 명조와 같은 눈높이)
- 자간 860/1000em (0.86em) · 글자를 칸 가운데로
- 세로 중심을 베이스라인 위 0.40em에 맞춤 (보통 명조와 같은 줄 위치)

`@font-face`는 `unicode-range`로 한글 음절만 이 폰트를 쓰고 기호·영문은 다음 글꼴(고운 바탕·프리텐다드)로
넘긴다. 폰트를 다시 만들 때:

```
cd repos/booknook
python3 tools/normalize-bang-font.py fonts/bang-handwriting-original.ttf fonts/bang-handwriting.ttf
```
