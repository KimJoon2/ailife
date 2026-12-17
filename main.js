// 인생이 그림: 몸 좌표 = tools\mascot\insaengi-T.svg, 옷 좌표(1024 판) = ox_lib web\build\npc\art.js
(() => {
  const I = '#72243e';
  const L = `stroke="${I}" stroke-width="18" stroke-linejoin="round" stroke-linecap="round"`;
  const WEAR = {
    cap: `<path d="M330 272Q334 130 481 130Q628 130 632 272Z" fill="#a9d4f5" ${L}/><path d="M324 274Q200 268 196 306Q320 330 500 282Z" fill="#a9d4f5" ${L}/>`,
    box: `<rect x="276" y="690" width="300" height="214" rx="16" fill="#ffd3b0" ${L}/><path d="M276 758H576" ${L}/><rect x="396" y="690" width="60" height="112" fill="#fac775" ${L}/>`,
    fedora: `<path d="M366 258L384 130Q430 96 481 130Q532 96 578 130L596 258Z" fill="#5b4a63" ${L}/><path d="M374 226H588" stroke="#c9b6f2" stroke-width="30"/><ellipse cx="481" cy="266" rx="206" ry="32" fill="#5b4a63" ${L}/>`,
    shades: `<path d="M352 372H470Q470 440 412 440Q352 440 352 372ZM492 366H612Q612 434 552 434Q492 434 492 366Z" fill="#2a1f30" ${L}/><path d="M296 380L352 376M470 374H492M612 370L668 372" ${L}/>`,
    glasses: `<circle cx="412" cy="398" r="54" fill="none" ${L}/><circle cx="547" cy="388" r="54" fill="none" ${L}/><path d="M466 392H493" ${L}/>`,
    clip: `<rect x="296" y="672" width="240" height="250" rx="20" fill="#ffd3b0" ${L}/><rect x="326" y="716" width="180" height="180" rx="8" fill="#fffdfb"/><path d="M350 760H480M350 806H480M350 852H430" stroke="#ee9dba" stroke-width="14" stroke-linecap="round"/><rect x="372" y="650" width="88" height="46" rx="14" fill="#fac775" ${L}/>`,
    police: `<path d="M334 216Q300 120 481 112Q662 120 628 216Z" fill="#33508a" ${L}/><path d="M346 214H616V268H346Z" fill="#fffdfb" ${L}/><path d="M340 270Q481 330 622 270Z" fill="#2c3e57" ${L}/><circle cx="481" cy="180" r="30" fill="#fac775" ${L}/>`,
    sheriff: `<path d="M352 258Q346 112 420 110Q452 110 481 132Q510 110 542 110Q616 112 610 258Z" fill="#3a3542" ${L}/><path d="M354 226H608" stroke="#fac775" stroke-width="22"/><path d="M214 236Q300 262 481 262Q662 262 748 236Q730 326 481 326Q232 326 214 236Z" fill="#3a3542" ${L}/><path d="M481 142L493 168L521 171L500 190L506 218L481 204L456 218L462 190L441 171L469 168Z" fill="#fac775" stroke="${I}" stroke-width="8" stroke-linejoin="round"/>`,
    racehat: `<path d="M306 330Q296 116 481 116Q666 116 656 330L600 344Q590 276 481 276Q372 276 362 344Z" fill="#fffdfb" ${L}/><path d="M446 120H516L510 274H452Z" fill="#fac775" ${L}/>`,
    flag: `<path d="M396 700L196 250" ${L}/><g transform="rotate(-24 196 250)"><rect x="30" y="238" width="180" height="132" rx="8" fill="#fffdfb" ${L}/><path d="M30 238h45v44h-45zM120 238h45v44h-45zM75 282h45v44h-45zM165 282h45v44h-45zM30 326h45v44h-45zM120 326h45v44h-45z" fill="${I}"/></g>`,
    headset: `<path d="M286 400Q272 196 481 196Q690 196 676 400" fill="none" stroke="${I}" stroke-width="44"/><path d="M286 400Q272 196 481 196Q690 196 676 400" fill="none" stroke="#fac775" stroke-width="16"/><rect x="248" y="350" width="70" height="118" rx="32" fill="#fac775" ${L}/><rect x="644" y="350" width="70" height="118" rx="32" fill="#fac775" ${L}/>`,
    laptop: `<rect x="280" y="700" width="310" height="196" rx="18" fill="#a9d4f5" ${L}/><circle cx="435" cy="798" r="24" fill="#fffdfb"/><path d="M240 912H630" ${L}/>`,
    bucket: `<path d="M358 268L392 138Q481 108 570 138L604 268Z" fill="#fac775" ${L}/><path d="M374 222Q481 252 588 222" fill="none" ${L}/><ellipse cx="481" cy="272" rx="186" ry="36" fill="#fac775" ${L}/>`,
    rod: `<path d="M400 690L112 190" ${L}/><path d="M112 190V430" stroke="#f4c0d1" stroke-width="8"/><g transform="translate(112 476)"><path d="M52 0L98-36V36Z" fill="#a9d4f5" ${L}/><path d="M-64 0Q0-58 58 0Q0 58-64 0Z" fill="#a9d4f5" ${L}/><circle cx="-28" cy="-6" r="8" fill="${I}"/></g>`
  };
  // 몸 색, 주둥이 색, 옷, 소개 칸 색
  const LOOK = {
    org:    ['#6b6278', '#d5cfe0', ['shades', 'fedora'], '#c9b6f2'],
    law:    ['#f7f4ff', '#e2dbf2', ['glasses', 'clip'], '#f4c0d1'],
    alba:   ['#f6cf66', '#fff1c9', ['cap', 'box'], '#fac775'],
    police: ['#85b7eb', '#e6f1fb', ['police'], '#a9d4f5'],
    sheriff: ['#d9b48c', '#f8ecdd', ['sheriff'], '#d8c3a5'],
    race:   ['#ef7f7d', '#ffdedd', ['racehat', 'flag'], '#f9b3a7'],
    tech:   ['#b39be8', '#ece4fc', ['headset', 'laptop'], '#c9b6f2'],
    fish:   ['#8bd3a0', '#e0f5e6', ['bucket', 'rod'], '#9fdcc4']
  };
  const body = (c, m) => `<g transform="translate(82 60) scale(4.3)" stroke-linecap="round" stroke-linejoin="round">
<path d="M150 172Q190 138 174 104Q164 86 147 94" fill="none" stroke="${I}" stroke-width="26"/><path d="M150 172Q190 138 174 104Q164 86 147 94" fill="none" stroke="${c}" stroke-width="16"/>
<ellipse cx="98" cy="130" rx="36" ry="22" fill="${c}" stroke="${I}" stroke-width="5"/>
<g transform="rotate(-4 98 128)"><path d="M76 32Q70 10 84 4M120 32Q126 10 112 4" fill="none" stroke="${I}" stroke-width="13"/><path d="M76 32Q70 10 84 4M120 32Q126 10 112 4" fill="none" stroke="#fac775" stroke-width="7"/>
<circle cx="98" cy="80" r="46" fill="${c}" stroke="${I}" stroke-width="5"/><g fill="#f4b3c8"><ellipse cx="68" cy="90" rx="6" ry="3.6"/><ellipse cx="128" cy="90" rx="6" ry="3.6"/></g>
<ellipse cx="98" cy="101" rx="21" ry="12.5" fill="${m}"/><path d="M57 99Q47 100 40 91M139 99Q149 100 156 91" fill="none" stroke="${I}" stroke-width="3"/>
<g fill="#33203a"><circle cx="82" cy="76" r="4.5"/><circle cx="114" cy="76" r="4.5"/><circle cx="93" cy="95" r="1.9"/><circle cx="103" cy="95" r="1.9"/></g><path d="M92 106Q98 107.2 104 106" fill="none" stroke="${I}" stroke-width="3"/></g>
<path transform="translate(0 14)" d="M22 176a22 22 0 0 1 24-32a26 26 0 0 1 42-14a28 28 0 0 1 46 4a22 22 0 0 1 32 28a18 18 0 0 1-6 36h-128a18 18 0 0 1-10-22z" fill="#fffdfb" stroke="${I}" stroke-width="5"/>
<ellipse cx="72" cy="134" rx="8.5" ry="6.5" fill="${c}" stroke="${I}" stroke-width="3.5"/><circle cx="137" cy="127" r="12.5" fill="#fac775" stroke="${I}" stroke-width="4"/><path d="M132 122h10M132 132h10M135 122v10M139 122v10" stroke="#854f0b" stroke-width="1.8"/>
<ellipse cx="124" cy="137" rx="8.5" ry="6.5" fill="${c}" stroke="${I}" stroke-width="3.5"/></g>`;

  const tabs = [...document.querySelectorAll('[role=tab]')];
  for (const t of tabs) {
    const [c, m, wear] = LOOK[t.dataset.look];
    t.insertAdjacentHTML('afterbegin', `<svg viewBox="60 40 904 960" aria-hidden="true">${body(c, m)}${wear.map(w => WEAR[w]).join('')}</svg>`);
  }
  const pick = (tab, focus) => {
    for (const t of tabs) {
      const on = t === tab;
      t.setAttribute('aria-selected', on);
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
    }
    document.documentElement.style.setProperty('--life', LOOK[tab.dataset.look][3]);
    if (focus) tab.focus();
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => {
      pick(t);
      // 소개가 화면 아래로 가려져 있으면 보이는 데까지만 내려요
      const p = document.getElementById(t.getAttribute('aria-controls'));
      if (p.getBoundingClientRect().bottom > innerHeight) p.scrollIntoView({ block: 'nearest' });
    });
    t.addEventListener('keydown', e => {
      const to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
      if (to === undefined) return;
      e.preventDefault();
      pick(tabs[(to + tabs.length) % tabs.length], true);
    });
  });
  pick(document.getElementById('t-alba'));

  for (const b of document.querySelectorAll('.copy')) b.addEventListener('click', async () => {
    const s = b.querySelector('span');
    try { await navigator.clipboard.writeText(b.dataset.copy); s.textContent = '복사했어요'; }
    catch { getSelection().selectAllChildren(b.querySelector('code')); s.textContent = 'Ctrl+C'; }
    setTimeout(() => { s.textContent = '복사'; }, 2000);
  });
})();
