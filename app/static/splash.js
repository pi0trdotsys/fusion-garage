// Ekran startowy: wskazówka przechodzi całą skalę, jak zegary po włączeniu zapłonu, i wraca na wolne obroty.
// Tylko na zimnym starcie, raz na kartę przeglądarki. Przeładowanie, przejście między dziennikiem a dashboardem
// i odświeżanie danych go nie pokazują. Strona ładuje się pod nim w tym samym czasie, a znika przez sam CSS.
(() => {
  const KEY = 'fusion.splash';
  try {
    if (sessionStorage.getItem(KEY)) return;
    sessionStorage.setItem(KEY, '1');
  } catch { /* pamięć karty zablokowana: ekran pokaże się przy każdym otwarciu strony */ }
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  // Kolory bierze ze strony: zielenie dashboardu (--g, --dim, --line) albo paletę dziennika (--bg, --acc, --mut).
  document.body.insertAdjacentHTML('afterbegin', `
<div id="splash" aria-hidden="true">
  <style>
    /* Rozmiar z ekranu zamiast inset: 0, bo szersza od telefonu tabela dziennika powiększa też elementy fixed. */
    #splash { position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; height: 100dvh; z-index: 10; display: grid; place-items: center;
      background: var(--bg, #000); color: var(--g, var(--acc)); animation: splash-out .16s .74s ease-in both; }
    #splash .gauge { width: min(56vw, 56vh, 340px); height: auto; margin-bottom: 7vh; fill: none; animation: splash-in .12s ease-out both; }
    #splash .track { stroke: var(--line, #262e39); }
    #splash .ticks { stroke: var(--dim, var(--mut)); }
    #splash .needle { animation: splash-needle .62s .08s ease-in-out both; }
    #splash .fill { stroke-dasharray: 270 300; animation: splash-fill .62s .08s ease-in-out both; }
    #splash .studio { position: absolute; bottom: clamp(14px, 5vh, 32px); display: flex; align-items: center; gap: 8px;
      color: var(--g, var(--fg)); font: 14px/1 "DejaVu Sans Mono", "Cascadia Mono", ui-monospace, monospace;
      animation: splash-in .3s .1s ease-out both; }
    #splash .studio svg { width: 32px; height: 24px; }
    @keyframes splash-out { to { opacity: 0; visibility: hidden; } }
    @keyframes splash-in { from { opacity: 0; } }
    @keyframes splash-needle { from { transform: rotate(-135deg); } 50% { transform: rotate(135deg); } to { transform: rotate(-99deg); } }
    @keyframes splash-fill { from { stroke-dashoffset: 270; } 50% { stroke-dashoffset: 0; } to { stroke-dashoffset: 234; } }
  </style>
  <svg class="gauge" viewBox="-100 -100 200 172">
    <path class="track" stroke-width="7" d="M-56.57 56.57A80 80 0 1 1 56.57 56.57"/>
    <path class="fill" stroke="currentColor" stroke-width="7" pathLength="270" d="M-56.57 56.57A80 80 0 1 1 56.57 56.57"/>
    <path class="ticks" stroke-width="2.5" d="M-62.2 62.2l-6.4 6.4M-88 0h-9M-62.2-62.2l-6.4-6.4M0-88v-9M62.2-62.2l6.4-6.4M88 0h9M62.2 62.2l6.4 6.4"/>
    <path class="needle" stroke="currentColor" stroke-width="4" d="M0 0V-66"/>
    <circle r="7" fill="currentColor"/>
  </svg>
  <div class="studio"><svg><use href="/static/studio.svg#mark"/></svg>NullPointer Studio</div>
</div>`);

  const splash = document.getElementById('splash');
  const close = () => { splash.remove(); removeEventListener('keydown', close, true); };
  splash.addEventListener('animationend', e => { if (e.target === splash) close(); });
  splash.addEventListener('click', close);
  addEventListener('keydown', close, true);
})();
