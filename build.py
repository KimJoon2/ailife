# 홈페이지 공지·이벤트·패치노트 만들기 (패치할 때 publish.ps1 이 자동으로 부름)
#   공지      = data/notices.json (맨 위가 최신. "dc": false 면 디코에 안 올림)
#   패치노트  = ai_life/html/patchnotes.json + 디코에만 있던 항목(pending/ai_discord/posts/patchnote-*.md)
#   이벤트    = ai_life/config_squarewall.lua 의 events (광장 전광판과 같은 목록)
# 기본은 본섭에 적용된 파일을 읽음 → 패치 전 내용이 먼저 공개되지 않음. 바꾸기: python build.py <ai_life 폴더>
import json, re, sys, html
from pathlib import Path
H = Path(__file__).resolve().parent
ROOT = H.parent
LIFE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'txData/Qbox_0C4D53.base/resources/[ai]/ai_life'
e = lambda s: html.escape(str(s))
def inline(s):  # 디코 글의 **굵게**, `코드` 만 바꿈
    s = re.sub(r'\*\*(.+?)\*\*', r'\1', e(s))
    return re.sub(r'`(.+?)`', r'<code>\1</code>', s)
# 공개하면 안 되는 것: 관리자용 글, 공무원·판사 급여/수당 금액
HIDE_T = re.compile(r'관리자용|스태프용')
HIDE_I = re.compile(r'(판사|공무원|경찰|보안국|국선).{0,60}(월급|수당|받아요).{0,30}\$|(판사|국선).{0,40}\$|(월급|수당).{0,12}\$|^관리자만 휴대폰|^관리자 차 스펙|^차고는 일반·한정|^F8 `?(basehere|crimeholds|plazanocar)|giveitem')
day = lambda d: f'{int(d[:4])}년 {int(d[5:7])}월 {int(d[8:10])}일'

def load_notes():
    notes = json.loads((LIFE / 'html/patchnotes.json').read_text(encoding='utf-8-sig'))
    live = {n['title'].strip() for n in notes}
    have = {re.sub(r'\W', '', x) for n in notes for x in n['items']}  # 제목만 바뀐 같은 내용은 한 번만
    last = max(n['date'] for n in notes)
    for f in sorted((ROOT / 'pending/ai_discord/posts').glob('patchnote-*.md')):
        d = re.search(r'\d{4}-\d\d-\d\d', f.name)[0]
        if d > last: continue
        for part in re.split(r'^#{2,3} ', f.read_text(encoding='utf-8-sig'), flags=re.M)[1:]:
            t, _, body = part.partition('\n')
            if t.strip() in live: continue
            items = [re.sub(r'^\s*(?:[-•*]|\d+[.)])\s+', '', x).strip() for x in body.splitlines()]
            items = [x for x in items if x and not re.fullmatch(r'-{3,}', x) and re.sub(r'\W', '', x) not in have]
            if items: notes.append({'title': t.strip(), 'date': d, 'items': items}); live.add(t.strip())
    out = []
    for n in notes:
        items = [x for x in n['items'] if not HIDE_I.search(x)]
        if items and not HIDE_T.search(n['title']): out.append({**n, 'items': items})
        hid = [x for x in n['items'] if HIDE_I.search(x)] if not HIDE_T.search(n['title']) else [n['title']]
        for x in hid: print('  숨김:', n['date'], x[:90])
    return out

def load_events():
    src = (LIFE / 'config_squarewall.lua').read_text(encoding='utf-8-sig')
    i = re.search(r'^\s*events\s*=\s*\{', src, re.M).end()
    depth, j = 1, i
    while depth: depth += {'{': 1, '}': -1}.get(src[j], 0); j += 1
    out = []
    for m in re.finditer(r"\{\s*(?:on\s*=\s*(\w+),\s*)?state\s*=\s*'(\w+)'(.*?)lines\s*=\s*\{(.*?)\}(.*?)\}", src[i:j], re.S):
        if m[1] == 'false' or re.search(r'\bon\s*=\s*false', m[3] + m[5]): continue
        g = lambda k: (re.search(k + r"\s*=\s*'([^']*)'", m[3] + m[5]) or [0, ''])[1]
        out.append({'state': m[2], 'title': g('title'), 'when': g('when'), 'where': g('where'), 'color': g('color'), 'lines': re.findall(r"'([^']*)'", m[4])})
    assert out, '이벤트 목록을 못 읽음'
    return out

NAV = [('notice', '공지'), ('event', '이벤트'), ('patch', '패치노트'), ('rules', '서버 규정')]
def page(key, title, desc, body, script=''):
    nav = ''.join(f'<a href="../{k}/"{" aria-current=page" if k == key else ""}>{t}</a>' for k, t in NAV)
    out = f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Ai 인생서버</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#4b3b80">
<meta property="og:title" content="Ai 인생서버 {title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://kimjoon2.github.io/ailife/assets/share.jpg">
<link rel="icon" href="../assets/icon.png">
<link rel="stylesheet" href="../style.css">
</head>
<body class="sub">
<header class="bar"><a class="home" href="../"><img src="../assets/logo.png" width="1024" height="512" alt="Ai 인생서버 홈페이지"></a><nav aria-label="메뉴">{nav}</nav></header>
<main class="doc">
<h1>{title}</h1>
<p class="lead">{desc}</p>
{body}
</main>
<footer>
  <a class="btn btn-main" href="https://discord.gg/bDxGQZgnQz" target="_blank" rel="noopener">디스코드 들어가기</a>
  <p class="links"><a href="../">홈페이지</a><a href="mailto:wlgnsp123@gmail.com">문의 wlgnsp123@gmail.com</a></p>
  <p class="legal">Ai 인생서버 IS NOT APPROVED, SPONSORED, OR ENDORSED BY ROCKSTAR GAMES.<br>Ai 인생서버는 Rockstar Games와 관계없는 개인 서버예요.</p>
</footer>
{script}</body>
</html>
'''
    (H / key).mkdir(exist_ok=True)
    (H / key / 'index.html').write_text(out, encoding='utf-8', newline='\n')

notes, events = load_notes(), load_events()
notices = json.loads((H / 'data/notices.json').read_text(encoding='utf-8'))

page('notice', '공지', '서버 소식과 오픈 안내를 올려요.', '\n'.join(
    f'<article class="post" id="{e(n["id"])}"><h2>{e(n["title"])}</h2><time datetime="{n["date"]}">{day(n["date"])}</time>'
    + f'<p>{e(n["summary"])}</p>' + ''.join(f'<p>{e(p)}</p>' for p in n.get('body', [])) + '</article>' for n in notices))

def evs(state, head):
    L = [x for x in events if x['state'] == state]
    if not L: return ''
    return f'<h2 class="group">{head}</h2>' + '\n'.join(
        f'<article class="post ev {e(x["color"])}"><h3>{e(x["title"])}</h3><span class="when">{e(x["when"])}</span><ul>'
        + ''.join(f'<li>{e(l)}</li>' for l in x['lines']) + '</ul>' + (f'<p class="where">장소: {e(x["where"])}</p>' if x['where'] else '') + '</article>' for x in L)
page('event', '이벤트', '지금 하는 이벤트와 곧 열릴 이벤트예요.', evs('now', '지금 하고 있어요') + '\n' + evs('soon', '준비하고 있어요'))

dates = sorted({n['date'] for n in notes}, reverse=True)
blocks = []
for i, d in enumerate(dates):
    L = [n for n in notes if n['date'] == d]
    blocks.append(f'<details class="day" id="{d}"{" open" if i < 2 else ""}><summary>{day(d)} <small>{len(L)}개</small></summary>'
        + ''.join(f'<section class="note"><h3>{inline(n["title"])}</h3><ul>' + ''.join(f'<li>{inline(x)}</li>' for x in n['items']) + '</ul></section>' for n in L) + '</details>')
page('patch', '패치노트', '서버에 새로 생기고 바뀐 것들이에요. 지난 글은 그때 기준이라 지금과 다를 수 있어요.',
    '<label class="find">패치노트에서 찾기<input id="q" type="search" placeholder="예: 낚시, 경찰, 레이싱"></label><p id="none" hidden>맞는 패치노트가 없어요. 다른 말로 찾아 보세요.</p>\n' + '\n'.join(blocks),
    '''<script>
(() => {
  const days = [...document.querySelectorAll('.day')], q = document.getElementById('q'), was = days.map(d => d.open);
  q.oninput = () => {
    const t = q.value.trim().toLowerCase(); let any = false;
    days.forEach((d, i) => {
      let hit = false;
      d.querySelectorAll('.note').forEach(n => { const ok = !t || n.textContent.toLowerCase().includes(t); n.hidden = !ok; hit = hit || ok; });
      d.hidden = !hit; d.open = t ? hit : was[i]; any = any || hit;
    });
    document.getElementById('none').hidden = any;
  };
  const jump = () => { const d = document.getElementById(location.hash.slice(1)); if (d && d.matches('.day')) { d.open = true; d.scrollIntoView(); } };
  addEventListener('hashchange', jump); jump();
})();
</script>
''')

# 첫 화면 '새 소식' 칸
ix = H / 'index.html'
s = ix.read_text(encoding='utf-8')
top = [n for n in notes if n['date'] == dates[0]][:4]
news = ('<!--NEWS-->\n<section class="news" id="news">\n  <h2 class="big">새 소식</h2>\n  <div>\n'
  + '    <section><h3><a href="notice/">공지</a></h3><ul>' + ''.join(f'<li><a href="notice/#{e(n["id"])}">{e(n["title"])}</a></li>' for n in notices[:4]) + '</ul></section>\n'
  + '    <section><h3><a href="event/">이벤트</a></h3><ul>' + ''.join(f'<li><a href="event/">{e(x["title"])}</a></li>' for x in events if x['state'] == 'now') + '</ul></section>\n'
  + f'    <section><h3><a href="patch/">패치노트</a></h3><ul>' + ''.join(f'<li><a href="patch/#{n["date"]}">{inline(n["title"])}</a></li>' for n in top) + '</ul></section>\n'
  + '  </div>\n</section>\n<!--/NEWS-->')
s, n = re.subn(r'<!--NEWS-->.*?<!--/NEWS-->', lambda m: news, s, flags=re.S)
assert n == 1, 'index.html 에 NEWS 자리가 없음'
ix.write_text(s, encoding='utf-8', newline='\n')
print(f'공지 {len(notices)} · 이벤트 {len(events)} · 패치노트 {len(notes)} ({len(dates)}일)')
