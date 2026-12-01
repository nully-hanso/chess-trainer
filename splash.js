// 시작 그림(로딩 화면). 앱을 새로 열 때(프로필 바꾸기로 다시 읽을 때는 빼고)와 30분 넘게 뒤에 있다 돌아올 때 보여요.
// index.html <head>의 짧은 스크립트가 하늘색 가림막을 먼저 깔고 이 파일을 불러요.
// 화면이 가로면 아이패드용(4:3), 세로면 아이폰용(9:16) 그림. 돌리면 그림도 바뀌어요.
// 그림에 그려진 막대 홈 위에 진짜 진행 막대를 얹고, 막대 끝에 폰 하나가 타고 가요.
// 진행: 페이지 글·글꼴·그림이 다 오면 끝. 최소 1.4초, 최대 6초. 아무 데나 누르면 바로 넘어가요.
(function () {
  'use strict';
  var root = document.documentElement;
  // 그림마다 크기와 막대 홈 위치(픽셀을 재서 정함), 잘리면 안 되는 부분(제목·막대) 비율
  var ART = {
    land: { src: 'img/splash/land-dec.webp', w: 1152, h: 864, bar: { x: 347, y: 771, w: 460, h: 35 }, safeW: 0.78, safeH: 0.9, bg: 'linear-gradient(#8BC6E4,#B4D5E5 48%,#CBDEEA 62%)' },
    port: { src: 'img/splash/port-dec.webp', w: 756, h: 1344, bar: { x: 134, y: 1214, w: 488, h: 41 }, safeW: 0.92, safeH: 0.9, bg: 'linear-gradient(#66AFDC,#8FC3E2 40%,#C7DDE9 60%)' }
  };
  var MIN_MS = 1400, MAX_MS = 6000, IMG_WAIT_MS = 3000, FADE_MS = 320;
  var reduce = false;
  try { reduce = matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { /* 그대로 */ }

  var t0 = Date.now(), shownAt = 0, closing = false, closed = false, tick = 0;
  var real = 0, shown = 0, ready = false;
  var el, stage, art, img, bar, fill, pawn, cur = null;

  function pick() { return innerWidth >= innerHeight ? 'land' : 'port'; }
  function unhide() { root.classList.remove('cs-splash'); }
  function finish() {
    closed = true; clearInterval(tick); unhide();
    if (el && el.parentNode) el.parentNode.removeChild(el);
    removeEventListener('resize', layout);
  }
  function close(instant) {
    if (closing || closed) return;
    closing = true; clearInterval(tick);
    if (!el || instant || reduce) { finish(); return; }
    el.classList.add('out'); el.style.pointerEvents = 'none';
    setTimeout(finish, FADE_MS + 30);
  }
  function setBar(p) {
    shown = Math.max(shown, Math.min(1, p));
    var pc = (shown * 100).toFixed(1) + '%';
    if (fill) fill.style.width = pc;
    if (pawn) pawn.style.left = pc;
    if (bar) bar.setAttribute('aria-valuenow', String(Math.round(shown * 100)));
  }

  // 꽉 채우기(cover)를 바라되 제목·막대가 잘리지 않을 만큼만 키워요. 남는 곳은 하늘·눈 색이 이어 줘요
  function layout() {
    if (!stage) return;
    var k = pick();
    if (k !== cur) {
      cur = k; art = ART[k];
      img.src = art.src; el.style.background = art.bg;
      var b = art.bar;
      bar.style.left = (b.x / art.w * 100) + '%';
      bar.style.top = (b.y / art.h * 100) + '%';
      bar.style.width = (b.w / art.w * 100) + '%';
      bar.style.height = (b.h / art.h * 100) + '%';
    }
    var W = innerWidth, H = innerHeight;
    var contain = Math.min(W / art.w, H / art.h);
    var cover = Math.max(W / art.w, H / art.h);
    var safe = Math.min(W / (art.safeW * art.w), H / (art.safeH * art.h));
    var s = Math.max(contain, Math.min(cover, safe));
    var w = art.w * s, h = art.h * s;
    stage.style.width = w + 'px'; stage.style.height = h + 'px';
    stage.style.left = (W - w) / 2 + 'px'; stage.style.top = (H - h) / 2 + 'px';
    stage.classList.toggle('lb-y', h < H - 1);
    stage.classList.toggle('lb-x', w < W - 1);
  }

  function step() {
    if (closing || closed || !el) return;
    var now = Date.now();
    // 다음 단계까지 조금씩 차오르게(실제보다 15% 넘게 앞서지 않고, 끝나기 전엔 92%까지)
    if (!ready) setBar(shown + (Math.min(0.92, real + 0.15) - shown) * 0.05);
    setBar(real);
    if ((ready && shownAt && now - shownAt >= MIN_MS) || now - t0 >= MAX_MS) {
      setBar(1); clearInterval(tick);
      setTimeout(function () { close(false); }, reduce ? 0 : 260);
    }
  }

  function mount() {
    el = document.createElement('div');
    el.className = 'cs-splash-layer' + (reduce ? ' still' : '');
    el.setAttribute('role', 'dialog');
    el.setAttribute('aria-label', '체스 첫걸음 불러오는 중. 누르면 넘어가요');
    el.innerHTML =
            '<div class="cs-stage"><img class="cs-img" alt="체스 첫걸음">' +
        '<div class="cs-bar" role="progressbar" aria-label="불러오는 중" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0">' +
          '<div class="cs-groove"><div class="cs-fill"></div></div>' +
          '<img class="cs-pawn" src="pieces/wp.svg" alt="" aria-hidden="true">' +
        '</div></div>';
    img = el.querySelector('.cs-img');
    stage = el.querySelector('.cs-stage'); bar = el.querySelector('.cs-bar');
    fill = el.querySelector('.cs-fill'); pawn = el.querySelector('.cs-pawn');
    el.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); close(false); });
    addEventListener('keydown', function onKey(e) {
      if (closing || closed) { removeEventListener('keydown', onKey); return; }
      if (e.key === 'Escape' || e.key === 'Enter' || e.key === ' ') close(false);
    });
    root.appendChild(el); // body가 아직 없을 수 있어서 html 바로 아래에
    layout();
    addEventListener('resize', layout);
    unhide();
    setBar(real);
  }

  // 진행 단계: 글 다 읽음(DOMContentLoaded) → 글꼴 → 그림까지 모두(load)
  var parts = { dom: 0.45, font: 0.2, load: 0.35 }, got = {};
  function mark(k) {
    if (got[k]) return; got[k] = 1;
    real = 0; for (var n in got) real += parts[n];
    ready = got.dom && got.font && got.load;
  }
  if (document.readyState !== 'loading') mark('dom'); else document.addEventListener('DOMContentLoaded', function () { mark('dom'); });
  if (document.readyState === 'complete') mark('load'); else addEventListener('load', function () { mark('load'); });
  try { document.fonts.ready.then(function () { mark('font'); }, function () { mark('font'); }); } catch (e) { mark('font'); }
  setTimeout(function () { mark('font'); }, 2500); // 글꼴이 늦으면 기다리지 않아요

  var st = document.createElement('style');
  st.textContent =
    '.cs-splash-layer{position:fixed;inset:0;z-index:2147483600;overflow:hidden;background:linear-gradient(#BDD7E4 0,#C9E0EB 46%,#EEF3F6 58%,#F4F7F9);opacity:1;' +
      'transition:opacity ' + FADE_MS + 'ms ease;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation;' +
      '-webkit-user-select:none;user-select:none}' +
    '.cs-splash-layer.out{opacity:0}' +
    '.cs-splash-layer.still,.cs-splash-layer.still *{transition:none!important;animation:none!important}' +
    '.cs-stage{position:absolute}' +
    '.cs-img{position:absolute;inset:0;width:100%;height:100%;display:block;-webkit-user-drag:none;pointer-events:none}' +
    '.lb-y .cs-img{-webkit-mask-image:linear-gradient(transparent,#000 4%,#000 97%,transparent);mask-image:linear-gradient(transparent,#000 4%,#000 97%,transparent)}' +
    '.lb-x .cs-img{-webkit-mask-image:linear-gradient(90deg,transparent,#000 4%,#000 96%,transparent);mask-image:linear-gradient(90deg,transparent,#000 4%,#000 96%,transparent)}' +
    // 그림에 칠해진 막대를 가리는 빈 홈(그림의 갈색) + 진짜로 차오르는 금색
    '.cs-bar{position:absolute}' +
    '.cs-groove{position:absolute;inset:0;border-radius:999px;overflow:hidden;background:linear-gradient(#6f4320,#8d5a33 50%,#9c6a43);box-shadow:inset 0 2px 3px rgba(40,20,5,.55)}' +
    '.cs-fill{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:999px;' +
      'background:linear-gradient(#ffe08f,#f6c453 55%,#e9a93a);box-shadow:inset 0 -2px 3px rgba(140,80,10,.3);transition:width .25s ease-out}' +
    '.cs-fill::after{content:"";position:absolute;left:4%;right:4%;top:16%;height:28%;border-radius:999px;background:rgba(255,255,255,.55)}' +
    // 막대 끝을 타고 가는 폰
    '.cs-pawn{position:absolute;bottom:8%;height:190%;width:auto;left:0;transform:translateX(-50%);transition:left .25s ease-out;' +
      'filter:drop-shadow(0 2px 2px rgba(60,30,5,.45));pointer-events:none}';
  document.head.appendChild(st);

  var pre = new Image();
  try { pre.fetchPriority = 'high'; } catch (e) { /* 모르면 그만 */ }
  var gaveUp = false;
  var wait = setTimeout(function () { gaveUp = true; close(true); }, IMG_WAIT_MS);
  pre.onerror = function () { clearTimeout(wait); close(true); };
  pre.onload = function () {
    clearTimeout(wait);
    if (gaveUp || closing || closed) return;
    try { sessionStorage.setItem('csSplashSeen', '1'); } catch (e) { /* 저장소가 없으면 그만 */ }
    mount();
    shownAt = Date.now();
    tick = setInterval(step, 50);
  };
  pre.src = ART[pick()].src;
})();
