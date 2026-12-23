# 홈페이지 상점 칸을 게임 설정에서 만들기 (publish.ps1 이 패치 때마다 부름). 손으로: python homepage/update-shop.py [--check]
# 읽는 곳: ai_life config.lua(박스·한정차·차량) · config_boat.lua · config_throne.lua · ox items.lua(치장 이름) · ai_menu config_menu.lua(이용권)
# 바뀌는 곳: index.html 의 <!--CARS-->, <!--SHOP--> 사이만. 사진은 손으로 넣음 → 구성이 바뀌면 '사진 확인' 이 나옴
import html, pathlib, re, sys
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; R = H.parent
rd = lambda p: re.sub(r'(?m)^\s*--.*$', '', (R / p).read_text(encoding='utf-8-sig'))
cfg, menu = rd('pending/ai_life/config.lua'), rd('pending/ai_menu/config_menu.lua')
throne, boat = rd('pending/ai_life/config_throne.lua'), rd('pending/ai_life/config_boat.lua')
items = rd('pending/staged/resources/[ox]/ox_inventory/data/items.lua')
e = html.escape

def one(pat, s, what):
    m = re.search(pat, s, re.S | re.M)
    if not m: sys.exit(f'상점: {what} 을(를) 설정에서 못 찾음')
    return m.group(1)
def block(s, start, what):  # start 뒤 첫 { 부터 짝이 맞는 } 까지
    i = s.find(start)
    if i < 0: sys.exit(f'상점: {what} 을(를) 설정에서 못 찾음')
    i = j = s.index('{', i); n = 0
    while True:
        n += {'{': 1, '}': -1}.get(s[j], 0); j += 1
        if n == 0: return s[i:j]
def box(name, season_var, seasons):
    row = one(rf'^Config\.{name} = (\{{.*?\}})\s*(?:--.*)?$', cfg, name)
    n = one(rf'^Config\.{season_var} = (\d+)', cfg, season_var)
    label = one(r"label = \('([^']+)'\)", row, name + ' 이름').replace('%d', n)
    return ('enabled = true' in row, label, int(one(r'price = (\d+)', row, name + ' 값')), block(block(cfg, f'Config.{seasons} = ', seasons), f'[{n}] = ', f'{seasons}[{n}]'))
ids = lambda b: re.findall(r"'([^']+)'", b)
def named(src, key, pat): return one(pat.replace('KEY', re.escape(key)), src, key + ' 이름')

skins, chairs = box('LimitedSkinBox', 'LimitedSkinSeason', 'LimitedSkinSeasons'), box('ChairBox', 'ChairBoxSeason', 'ChairBoxSeasons')
chij, cars = box('ChijangBox', 'ChijangBoxSeason', 'ChijangBoxSeasons'), box('LimitedBox', 'LimitedSeason', 'LimitedSeasons')
car_rows = re.findall(r"model = '([^']+)',\s*label = '([^']+)'", cars[3])
skin_names = [re.sub(r'\s*\(.*?\)', '', named(cfg, k, r"model = 'KEY',\s*label = '([^']+)'")) for k in ids(skins[3])]
chair_names = [named(throne, k, r"model = 'KEY', label = '([^']+)'") for k in ids(chairs[3])]
chij_names = [named(items, k, r"\['KEY'\] = \{\s*label = '([^']+)'") for k in ids(chij[3])]
CARDS = [
    (skins, skin_names, 'shop-skinbox.jpg', '입으면 캐릭터가 통째로 바뀌어요.', '스킨'),
    (chairs, chair_names, 'shop-chairbox.jpg', '꺼내 놓고 앉거나 누워요.', '의자'),
    (chij, chij_names, 'shop-chijangbox.jpg', 'F10에서 달아요.', '치장'),
    (cars, [l for _, l in car_rows], 'shop-limitedbox.jpg', '', '차'),
]
cards = [c for c in CARDS if c[0][0]]
if any(not c[1] for c in cards): sys.exit('상점: 박스에서 나오는 목록이 비었음')
same = len({c[0][2] for c in cards}) == 1
ix = H / 'index.html'; old = ix.read_text(encoding='utf-8'); note = []

def card(c):
    (_, label, price, _), names, img, tail, kind = c
    sig = ','.join(names); prev = re.search(rf'data-img="{re.escape(img)}" data-has="([^"]*)"', old)
    if prev and html.unescape(prev.group(1)) != sig: note.append(f'사진 확인: assets/{img} (구성이 바뀜 → {sig})')
    if not (H / 'assets' / img).exists(): sys.exit(f'상점: 사진 없음 assets/{img}')
    text = f"{', '.join(names)} 중 하나가 랜덤으로 나와요.{' ' + tail if tail else ''}{'' if same else f' {price:,} Cash예요.'}"
    return (f'    <article class="good box" data-img="{img}" data-has="{e(sig)}">\n      <img src="assets/{img}" width="1000" height="500" loading="lazy" alt="{e(label)}에서 나오는 {kind} 모습">\n'
            f'      <h3>{e(label)}</h3>\n      <p>{e(text)}</p>\n    </article>')

prods = re.findall(r"\{ id = '([^']+)', cat = '[^']+', label = '([^']+)', price = (\d+), currency = 'cash'.*?short = '([^']+)'", block(menu, 'products = ', '이용권 목록'), re.S)
gacha = one(r"id = 'gacha', label = '([^']+)'", menu, '인생뽑기')
n_car = len(re.findall(r'\bmodel = ', block(block(cfg, 'Config.Shop = ', '상점'), 'vehicles = ', '차량 상점')))
n_boat = len(re.findall(r'\bmodel = ', block(block(boat, 'Config.BoatShop = ', '보트 상점'), 'boats = ', '보트 목록')))
if not n_car or not n_boat: sys.exit('상점: 차나 보트 수가 0')
more = [(gacha, f'5대차 맥비와 {cars[1].split()[0]} 한정차·한정 스킨·한정 치장·의자가 나와요')]
more += [(l, f'{s} · {int(p):,} Cash') for _, l, p, s in prods]
more += [(f'차 {n_car}종 · 보트 {n_boat}종', '3D로 돌려 보고 게임 돈으로 사요')]
price_line = f'박스는 모두 {cards[0][0][2]:,} Cash예요.' if cards and same else ''
shop = ('  <div class="shop-head">\n    <h2 class="big">F5를 누르면<br>상점이 열려요</h2>\n'
        f'    <p>어디서나 열 수 있어요. 차와 보트는 게임 돈으로, 나머지는 Cash로 사요. {price_line}</p>\n  </div>\n  <div class="goods">\n' + '\n'.join(map(card, cards)) +
        '\n  </div>\n  <dl class="more">\n' + '\n'.join(f'    <div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a, b in more) + '\n  </dl>')
lis = ''
for model, label in car_rows:
    img = f"car-{model.replace('unmarked_', '')}.png"
    pic = f'<img src="assets/{img}" loading="lazy" alt="">' if (H / 'assets' / img).exists() else ''
    if not pic: note.append(f'사진 확인: assets/{img} 없음 ({label}) → 이름만 나옴')
    lis += f'<li>{pic}{e(label)}</li>'

new = old
for key, body in (('CARS', f'<ul class="cars">{lis}</ul>'), ('SHOP', '\n' + shop + '\n')):
    new, n = re.subn(rf'(<!--{key}-->).*?(<!--/{key}-->)', lambda m: m.group(1) + body + m.group(2), new, flags=re.S)
    if n != 1: sys.exit(f'index.html 에 {key} 자리가 없음')
new = re.sub(r'(5대차 맥비와 시즌)\d+( 한정차 )\d+(종)', lambda m: f"{m.group(1)}{re.search(r'[0-9]+', cars[1]).group(0)}{m.group(2)}{len(car_rows)}{m.group(3)}", new)
for x in note: print('WARN homepage', x)
if '--check' in sys.argv: print('상점: 최신' if new == old else '상점: 바뀔 것 있음'); sys.exit(new != old)
if new != old: ix.write_text(new, encoding='utf-8', newline='\n')
print('상점:', '바뀜' if new != old else '그대로', f'· 박스 {len(cards)}종 · 차 {n_car} · 보트 {n_boat} · 이용권 {len(prods)}')
