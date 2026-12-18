# 홈페이지 공지·이벤트·패치노트 만들기 (패치할 때 publish.ps1 이 자동으로 부름)
#   공지      = data/notices.json (맨 위가 최신. "dc": false 면 디코에 안 올림)
#   패치노트  = ai_life/html/patchnotes.json + 디코에만 있던 항목(pending/ai_discord/posts/patchnote-*.md)
#   이벤트    = ai_life/config_squarewall.lua 의 events (광장 전광판과 같은 목록)
#   초대 이벤트 = ai_discord data/invite_event.json 의 page 가 true 일 때만 invite/ 를 만듦. 미리 보기: python build.py --invite-preview → _preview/ (안 올라감)
# 기본은 본섭에 적용된 파일을 읽음 → 패치 전 내용이 먼저 공개되지 않음. 바꾸기: python build.py <ai_life 폴더>
import importlib.util
import json, re, sys, html
from pathlib import Path
H = Path(__file__).resolve().parent
ROOT = H.parent
PREVIEW = '--invite-preview' in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith('--')]
LIFE = Path(args[0]) if args else ROOT / 'txData/Qbox_0C4D53.base/resources/[ai]/ai_life'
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

LIVE = json.loads((H / 'data/live_events.json').read_text(encoding='utf-8'))  # 지금 진행 중인 시즌 {제목: 기간 글}. 시즌이 끝나면 그 줄을 지움
def load_events():
    src = (LIFE / 'config_squarewall.lua').read_text(encoding='utf-8-sig')
    i = re.search(r'^\s*events\s*=\s*\{', src, re.M).end()
    depth, j = 1, i
    while depth: depth += {'{': 1, '}': -1}.get(src[j], 0); j += 1
    out = []
    body = src[i:j]
    # events 의 live = {...}: 진행 중(LIVE 에 제목이 있음)이면 그 글로 바꾸고, 아니면 빼고 읽음
    for m in list(re.finditer(r"\{[^{}]*?lines\s*=\s*\{[^{}]*\},?[^{}]*?live\s*=\s*(\{[^{}]*\{[^{}]*\}[^{}]*\})\s*\}", body)):
        t = re.search(r"title\s*=\s*'([^']*)'", m[1])[1]
        if t in LIVE: body = body.replace(m[0], m[1].replace("lines", f"when = '{LIVE[t]}', lines", 1))
    for m in re.finditer(r"\{\s*(?:on\s*=\s*(\w+),\s*)?state\s*=\s*'(\w+)'(.*?)lines\s*=\s*\{(.*?)\}(.*?)\}", body, re.S):
        if m[1] == 'false' or re.search(r'\bon\s*=\s*false', m[3] + m[5]): continue
        g = lambda k: (re.search(k + r"\s*=\s*'([^']*)'", m[3] + m[5]) or [0, ''])[1]
        out.append({'state': m[2], 'title': g('title'), 'when': g('when'), 'where': g('where'), 'color': g('color'), 'lines': re.findall(r"'([^']*)'", m[4])})
    assert out, '이벤트 목록을 못 읽음'
    return out

CS_LINK = '<a href="https://discord.gg/bDxGQZgnQz" target="_blank" rel="noopener">고객센터</a>'  # 위쪽 메뉴 고객센터 = 디코 초대 링크
NAV = [('notice', '공지'), ('event', '이벤트'), ('patch', '패치노트'), ('rules', '서버 규정')]
def page(key, title, desc, body, script='', wide=False, share='https://kimjoon2.github.io/ailife/assets/share.jpg'):  # wide = 제목·폭 없이 body 만 (이벤트 페이지)
    nav = ''.join(f'<a href="../{k}/"{" aria-current=page" if k == key else ""}>{t}</a>' for k, t in NAV) + CS_LINK
    head = '<main class="inv">' if wide else f'<main class="doc">\n<h1>{title}</h1>\n<p class="lead">{desc}</p>'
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
<meta property="og:image" content="{share}">
<link rel="icon" href="../assets/icon.png">
<link rel="stylesheet" href="../style.css">
</head>
<body class="sub">
<header class="bar"><a class="home" href="../"><img src="../assets/logo.png" width="1024" height="512" alt="Ai 인생서버 홈페이지"></a><nav aria-label="메뉴">{nav}</nav></header>
{head}
{body}
</main>
<footer>
  <a class="btn btn-main" href="https://discord.gg/bDxGQZgnQz" target="_blank" rel="noopener">디스코드 들어가기</a>
  <p class="links"><a href="../">홈페이지</a><a href="https://discord.gg/bDxGQZgnQz" target="_blank" rel="noopener">문의하기 (디스코드 고객센터)</a></p>
  <p class="legal">Ai 인생서버 IS NOT APPROVED, SPONSORED, OR ENDORSED BY ROCKSTAR GAMES.<br>Ai 인생서버는 Rockstar Games와 관계없는 개인 서버예요.</p>
</footer>
{script}</body>
</html>
'''
    (H / key).mkdir(exist_ok=True)
    (H / key / 'index.html').write_text(out, encoding='utf-8', newline='\n')

def invite_page(key, dc):  # 첫 화면 = ai_discord/branding/invite/hero.html (홈페이지 메인에도 같이 걸림), 나머지 글 = page.html, 마스코트 = art.py, 경품·날짜 = data/invite_event.json
    c = json.loads((dc / 'data/invite_event.json').read_text(encoding='utf-8-sig'))
    A = dc / 'branding/invite'
    read = lambda f: (A / f).read_text(encoding='utf-8-sig')
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location('invite_art', A / 'art.py')
    art = importlib.util.module_from_spec(spec); spec.loader.exec_module(art)
    d = lambda s: f'{int(s[5:7])}월 {int(s[8:10])}일' + (f' {s[11:16]}' if s[11:16] else '')
    m, on = int(c['needMinutes']), bool(c.get('enabled') is True and c['start'])  # [#1185] 마감 칸이 비면 마감 없음
    dc_btn = lambda t: f'<a class="btn btn-main" href="https://discord.gg/bDxGQZgnQz" target="_blank" rel="noopener">{t}</a>'
    look = {1: 'blue crown joy', 2: 'yellow party joy', 3: 'green party'}
    got = lambda s: f'<img src="{s["img"]}" alt="">' if s.get('img') else f'[[{s["art"]}]]' if s.get('art') else f'<span class="role">{e(c["role"])}</span>'
    def show(p, base):
        name, _, full = p['name'].partition(' (')
        star = '<svg class="burst" viewBox="-104 -104 208 208" aria-hidden="true"><use href="#star"/></svg>' if p['rank'] == 1 else ''
        small = (e(full.rstrip(')')) + ' · ' if full else '') + f'{p["winners"]}명'
        return f'<li><span class="pic">{star}<img src="{base}{p["img"]}" alt=""><b class="rank">{p["rank"]}등</b>[[{look.get(p["rank"], "blue")}]]</span><span class="what">{e(name)}<small>{small}</small></span></li>'
    n, rule = 0, []
    for p in c['prizes']:
        a, n = n + 1, n + p['winners']; rule.append((f'{a}위가' if a == n else f'{a}~{n}위가') + f' {p["rank"]}등')
    rep = {
        'when': (f"초대 {d(c['start'])} ~ {d(c['joinEnd'])} · 플레이 시간은 {d(c['playEnd'])}까지" if c.get('joinEnd') and c.get('playEnd') else f"{d(c['start'])}부터 진행 중이에요. 끝날 때는 공지로 알려드려요") if on else '곧 시작해요. 날짜는 공지로 알려드려요',
        'title': e(c['title']), 'symbols': art.symbols(), 'rule': '인정된 초대가 많은 순서로 순위를 정해요. ' + ', '.join(rule) + '이에요. 수가 같으면 그 수를 먼저 채운 사람이 앞이에요.',
        'soon': '' if on else '<p class="soon">적기 버튼은 이벤트가 시작되면 열려요</p>',
        'steps': ''.join(f'<li>{art.heads(int(s["count"]))}<b>{s["count"]}명</b><div class="got">{got(s)}</div><span class="name">{e(s["name"])}</span></li>' for s in c['steps']),
        'hours': f'{m // 60}시간' if m % 60 == 0 else f'{m}분', 'days': str(c['minAccountDays'])}
    fill = lambda t, **k: art.fill(re.sub(r'\{\{(\w+)\}\}', lambda x: {**rep, **k}[x[1]], t))
    def hero(base, h, nav, more):
        return fill(read('hero.html'), h=h, nav=nav, show=''.join(show(p, base) for p in c['prizes']),
                    buttons=dc_btn('디스코드에 적으러 가기' if on else '디스코드 먼저 들어가기') + f'<a class="btn" href="{more}">자세한 방법 보기</a>')
    desc = '디스코드에 친구를 데려오면 지슈스, 치킨, 스타벅스 기프티콘을 드려요.'
    page(key, e(c['title']), desc, fill(read('page.html'), hero=hero('', 'h1', '', '#link')), wide=True, share=f'https://kimjoon2.github.io/ailife/{key}/share.jpg')
    for f in [x['img'] for x in c['prizes'] + c['steps'] if x.get('img')] + ['share.jpg']:
        if (A / f).exists(): (H / key / f).write_bytes((A / f).read_bytes())
    return c, lambda nav: hero(f'{key}/', 'h2', nav, f'{key}/')
def home_top(s, hero):  # 홈페이지 메인 맨 위 칸. 이벤트가 꺼지면 비움
    s = re.sub(r'<!--INVITE-->.*?<!--/INVITE-->\n', '', s, flags=re.S)
    if not hero: return s
    nav = re.search(r'<nav class="nav".*?</nav>', s, re.S)[0]
    out = '<!--INVITE-->\n' + hero(nav) + '<style>.hero .nav{display:none}.hero{padding-top:44px}</style>\n<!--/INVITE-->\n'
    assert s.count('<header class="hero">') == 1
    return s.replace('<header class="hero">', out + '<header class="hero">')
DC = LIFE.parent / 'ai_discord'
if PREVIEW:
    _, top = invite_page('_preview', ROOT / 'pending/ai_discord')
    t = home_top((H / 'index.html').read_text(encoding='utf-8'), top)
    (H / '_preview/home.html').write_text(t.replace('<head>', '<head><base href="../">'), encoding='utf-8', newline='\n')
    print('미리 보기: _preview/index.html, _preview/home.html'); sys.exit()
INVITE = TOP = None
try: INVITE = json.loads((DC / 'data/invite_event.json').read_text(encoding='utf-8-sig'))
except FileNotFoundError: pass
if INVITE and INVITE.get('page') is True: _, TOP = invite_page('invite', DC)
else:
    INVITE = None
    for f in (H / 'invite').glob('*'): f.unlink()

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
page('event', '이벤트', '지금 하는 이벤트와 곧 열릴 이벤트예요.',
    (f'<article class="post ev yellow"><h3>{e(INVITE["title"])}</h3><p>친구를 데려와서 같이 놀면 경품을 받아요. <a href="../invite/">참여 방법과 경품 보기</a></p></article>' if INVITE else '') + evs('now', '지금 하고 있어요') + '\n' + evs('soon', '준비하고 있어요'))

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
s = home_top(ix.read_text(encoding='utf-8'), TOP)
top = [n for n in notes if n['date'] == dates[0]][:4]
news = ('<!--NEWS-->\n<section class="news" id="news">\n  <h2 class="big">새 소식</h2>\n  <div>\n'
  + '    <section><h3><a href="notice/">공지</a></h3><ul>' + ''.join(f'<li><a href="notice/#{e(n["id"])}">{e(n["title"])}</a></li>' for n in notices[:4]) + '</ul></section>\n'
  + '    <section><h3><a href="event/">이벤트</a></h3><ul>' + (f'<li><a href="invite/">{e(INVITE["title"])}</a></li>' if INVITE else '') + ''.join(f'<li><a href="event/">{e(x["title"])}</a></li>' for x in events if x['state'] == 'now') + '</ul></section>\n'
  + f'    <section><h3><a href="patch/">패치노트</a></h3><ul>' + ''.join(f'<li><a href="patch/#{n["date"]}">{inline(n["title"])}</a></li>' for n in top) + '</ul></section>\n'
  + '  </div>\n</section>\n<!--/NEWS-->')
s, n = re.subn(r'<!--NEWS-->.*?<!--/NEWS-->', lambda m: news, s, flags=re.S)
assert n == 1, 'index.html 에 NEWS 자리가 없음'
ix.write_text(s, encoding='utf-8', newline='\n')
print(f'공지 {len(notices)} · 이벤트 {len(events)} · 패치노트 {len(notes)} ({len(dates)}일)')
