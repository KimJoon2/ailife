# 규정이 바뀌면: python homepage/update-rules.py → 커밋·푸시하면 홈페이지 규정도 바뀜
# 원본 = rules-page\publish\index.html (공개용. 월급 금액을 뺀 것)
import re, pathlib
here = pathlib.Path(__file__).resolve().parent
s = (here.parent / 'rules-page/publish/index.html').read_text(encoding='utf-8')
s = re.sub(r'<meta name="claude:search" content="([^"]*)">', r'<meta name="description" content="Ai 인생서버(한국어 FiveM RP 서버)의 전체 규정이에요.">\n<link rel="icon" href="../assets/icon.png">', s)
s = re.sub(r'<meta name="claude:[^>]*>\n?', '', s)
BAR = '<body><header class="bar"><a class="home" href="../"><img src="../assets/logo.png" width="1024" height="512" alt="Ai 인생서버 홈페이지"></a><nav aria-label="메뉴"><a href="../notice/">공지</a><a href="../event/">이벤트</a><a href="../patch/">패치노트</a><a href="../rules/" aria-current="page">서버 규정</a><a href="https://discord.gg/bDxGQZgnQz" target="_blank" rel="noopener">고객센터</a></nav></header>'
s, n = re.subn(r'<body>', lambda m: BAR, s, count=1)
assert n == 1, '규정 페이지 머리말을 못 찾음'
# 홈페이지 색·글꼴로 맞추기 + 폰에서 긴 글자 줄바꿈
CSS = """<style>
@font-face{font-family:Jua;src:url(../assets/Jua-Regular.ttf) format("truetype");font-display:swap}
:root{--bg:#fffdfb;--surface:#fff;--fg:#72243e;--muted:#8d4f65;--line:#f4c0d1;--accent:#a2305a;--accent-soft:#ffe3ec;--warn:#b3261e;--mark:#ffe08a;--display:Jua,"Malgun Gothic",sans-serif;--body:Jua,"Malgun Gothic",sans-serif}
body{margin:0;padding:0;font-size:17px;font-synthesis:none;word-break:keep-all;overflow-wrap:anywhere}
.wrap{width:min(1120px,100% - 32px)}
.bar{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:4px 24px;padding:10px max(16px,(100% - 1120px)/2);background:#4b3b80}
.bar img{display:block;width:132px;height:auto;filter:drop-shadow(2px 0 #fff) drop-shadow(-2px 0 #fff) drop-shadow(0 2px #fff) drop-shadow(0 -2px #fff)}
.bar nav{display:flex;flex-wrap:wrap;gap:6px}
.bar nav a{padding:5px 13px;border-radius:999px;color:#fff;text-decoration:none}
.bar nav a[aria-current]{background:#fac775;color:#72243e}
@media(max-width:820px){.bar,.bar nav{justify-content:center}}
</style>
</head>"""
s = re.sub(r'<link[^>]*fonts\.(?:googleapis|gstatic)[^>]*>\n?', '', s)
s = s.replace('<html lang="ko">', '<html lang="ko" data-theme="light">', 1).replace('</head>', CSS, 1)
# 주제별 탭 (12-18): 탭을 누르면 그 주제의 장만 보임. 검색할 땐 전체에서 찾음. 장 번호가 바뀌면 여기 고치기
TABS = [
    ('기본 규칙', 'ch1 ch2 ch3 ch4 ch5 ch6 ch7'),
    ('음성·채팅', 'ch8'),
    ('차량', 'ch9'),
    ('직업·알바', 'ch10'),
    ('경제·거래', 'ch11'),
    ('팩션·조직', 'ch12'),
    ('공무원 RP', 'ch13'),
    ('스토리 RP', 'ch14 ch15 ch23'),
    ('형법·법원', 'ch16 ch21 ch22'),
    ('신고·처벌', 'ch17 ch18 ch19 ch20'),
]
ids = set(re.findall(r'<section class="ch" id="(ch\d+)"', s))
used = set(' '.join(c for _, c in TABS).split())
assert ids == used, f'탭에 빠졌거나 없는 장: {sorted(ids ^ used)}'
tabbar = '<div class="tabs" role="tablist" aria-label="규정 주제">' + ''.join(
    f'<button type="button" role="tab" data-ch="{c}">{n}</button>' for n, c in TABS) + '</div>\n'
s, n = re.subn(r'(<main id="rules">\n?)', lambda m: m.group(1) + tabbar, s, count=1)
assert n == 1, 'main 을 못 찾음'
TAB_CSS = """<style>
.tabs{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:6px;padding:10px 0;background:var(--bg);border-bottom:1px solid var(--line)}
.tabs button{font:inherit;font-size:15px;padding:6px 14px;border-radius:999px;border:1px solid var(--line);background:var(--surface);color:var(--fg);cursor:pointer}
.tabs button:hover{background:var(--accent-soft)}
.tabs button[aria-selected="true"]{background:var(--accent);border-color:var(--accent);color:#fff}
body.searching .tabs button[aria-selected="true"]{background:var(--surface);color:var(--fg);border-color:var(--line)}
section.ch.off,.toc li.off,main [hidden]{display:none!important}
</style>
</head>"""
TAB_JS = """<script>
(function(){
  var btns=[].slice.call(document.querySelectorAll('.tabs button'));
  var secs=[].slice.call(document.querySelectorAll('section.ch'));
  var links=[].slice.call(document.querySelectorAll('.toc ol a'));
  var q=document.getElementById('q'), cur=0;
  function tabOf(id){for(var i=0;i<btns.length;i++){if((' '+btns[i].dataset.ch+' ').indexOf(' '+id+' ')>-1)return i}return 0}
  function show(i,scroll){
    cur=i; var set=' '+btns[i].dataset.ch+' ', all=q&&q.value.trim();
    document.body.classList.toggle('searching',!!all);
    btns.forEach(function(b,j){b.setAttribute('aria-selected',j===i?'true':'false')});
    secs.forEach(function(x){x.classList.toggle('off',!all&&set.indexOf(' '+x.id+' ')<0)});
    links.forEach(function(a){a.parentNode.classList.toggle('off',!all&&set.indexOf(' '+a.getAttribute('href').slice(1)+' ')<0)});
    if(scroll)document.getElementById('rules').scrollIntoView();
  }
  btns.forEach(function(b,i){b.addEventListener('click',function(){
    if(q&&q.value){q.value='';q.dispatchEvent(new Event('input'))}
    history.replaceState(null,'','#'+b.dataset.ch.split(' ')[0]); show(i,true)})});
  links.forEach(function(a){a.addEventListener('click',function(){show(tabOf(a.getAttribute('href').slice(1)))})});
  if(q)q.addEventListener('input',function(){show(cur)});
  window.addEventListener('hashchange',function(){show(tabOf(location.hash.slice(1)))});
  var h=location.hash.slice(1); show(h?tabOf(h):0); if(h&&document.getElementById(h))document.getElementById(h).scrollIntoView();
})();
</script>
</body>"""
s = s.replace('</head>', TAB_CSS, 1)
i = s.rfind('</body>'); assert i > 0
s = s[:i] + TAB_JS + s[i + len('</body>'):]
(here / 'rules').mkdir(exist_ok=True)
(here / 'rules/index.html').write_text(s, encoding='utf-8', newline='\n')
print('rules/index.html', len(s))
