# 규정이 바뀌면: python homepage/update-rules.py → 커밋·푸시하면 홈페이지 규정도 바뀜
# 원본 = rules-page\publish\index.html (공개용. 월급 금액을 뺀 것)
import re, pathlib
here = pathlib.Path(__file__).resolve().parent
s = (here.parent / 'rules-page/publish/index.html').read_text(encoding='utf-8')
s = re.sub(r'<meta name="claude:search" content="([^"]*)">', r'<meta name="description" content="Ai 인생서버(한국어 FiveM RP 서버)의 전체 규정이에요.">\n<link rel="icon" href="../assets/icon.png">', s)
s = re.sub(r'<meta name="claude:[^>]*>\n?', '', s)
s, n = re.subn(r'(<header class="top">)', r'\1\n    <a href="../" style="color:var(--accent);font-weight:600;white-space:nowrap">← 홈페이지</a>', s, count=1)
assert n == 1, '규정 페이지 머리말을 못 찾음'
# 홈페이지 색·글꼴로 맞추기 + 폰에서 긴 글자 줄바꿈
CSS = """<style>
@font-face{font-family:Jua;src:url(../assets/Jua-Regular.ttf) format("truetype");font-display:swap}
:root{--bg:#fffdfb;--surface:#fff;--fg:#72243e;--muted:#8d4f65;--line:#f4c0d1;--accent:#a2305a;--accent-soft:#ffe3ec;--warn:#b3261e;--mark:#ffe08a;--display:Jua,"Malgun Gothic",sans-serif;--body:Jua,"Malgun Gothic",sans-serif}
body{margin:0;font-size:17px;font-synthesis:none;word-break:keep-all;overflow-wrap:anywhere}
</style>
</head>"""
s = re.sub(r'<link[^>]*fonts\.(?:googleapis|gstatic)[^>]*>\n?', '', s)
s = s.replace('<html lang="ko">', '<html lang="ko" data-theme="light">', 1).replace('</head>', CSS, 1)
(here / 'rules').mkdir(exist_ok=True)
(here / 'rules/index.html').write_text(s, encoding='utf-8', newline='\n')
print('rules/index.html', len(s))
