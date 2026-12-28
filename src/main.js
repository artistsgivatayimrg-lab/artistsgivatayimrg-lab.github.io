(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
document.documentElement.classList.add('js');
const now = new Date(), day = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`;
$$('[data-s]').forEach((p) => p.prepend(p.dataset.e < day ? 'הסתיימה. ' : p.dataset.s <= day ? 'מוצגת עכשיו. ' : 'בקרוב. '));
if ($('[data-ev]') && $$('[data-e]').every((p) => p.dataset.e < day)) $('[data-ev]').textContent = 'תערוכות שהיו';
$$('[data-msg]').forEach((a) => a.addEventListener('click', () => { const t = $('.toast'); try { navigator.clipboard.writeText(a.dataset.msg).then(() => { t.textContent = "הודעה מוכנה הועתקה. מדביקים אותה בצ'אט."; setTimeout(() => { t.textContent = ''; }, 6000); }, () => {}); } catch (e) {} }));
if (!$('dialog')) return;
const D = JSON.parse($('#data').textContent), W = D.works, n = W.length;
const mq = matchMedia('(prefers-reduced-motion: reduce)');
const wall = (w) => { document.body.dataset.wall = w.wall; $('dialog').dataset.wall = w.wall; };
let i = 0;

/* wall of frames */
const rail = $('.rail'), fr = rail ? $$('.w', rail) : [];
function lay() {
  if (!rail) { wall(W[i]); return; }
  const ww = innerWidth, phone = ww <= 760, pad = phone ? 34 : 100, w = fr.map((e) => e.offsetWidth), xs = { 0: 0 }, half = Math.floor(n / 2);
  for (const s of [1, -1]) { let x = 0, p = w[i] * 0.5; for (let q = 1; q <= half; q++) { const c = w[((i + s * q) % n + n) % n] * 0.38; x += p + c + pad; p = c; xs[s * q] = x; } }
  fr.forEach((e, j) => {
    let k = j - i; if (k > n / 2) k -= n; if (k < -n / 2) k += n;
    const a = Math.abs(k), s = Math.sign(k);
    e.style.transform = `translate(-50%,-50%) translateX(${-s * xs[k]}px) translateZ(${a ? -170 - a * 60 : 0}px) rotateY(${s * (phone ? 28 : 34)}deg)`;
    e.style.zIndex = 20 - a; e.style.opacity = a > 2 ? 0 : 1; e.style.pointerEvents = a > 2 ? 'none' : ''; e.tabIndex = a > 1 ? -1 : 0;
    e.setAttribute('aria-label', (k ? 'לעבור אל: ' : 'לראות מקרוב: ') + W[j].alt);
    if (a <= 2) $('img', e).loading = 'eager';
  });
  const c = $('.cap'); $('.n', c).textContent = D.artist ? (W[i].title || W[i].name) : W[i].name; $('.d', c).textContent = D.artist ? W[i].sub : W[i].line;
  wall(W[i]);
}
const go = (j) => { i = (j % n + n) % n; lay(); };
let sx = null, swiped = false;
if (rail) {
rail.addEventListener('pointerdown', (e) => { sx = e.clientX; swiped = false; });
addEventListener('pointerup', (e) => { if (sx === null) return; const dx = e.clientX - sx; sx = null; if (Math.abs(dx) > 45) { swiped = true; setTimeout(() => { swiped = false; }, 60); go(i + (dx > 0 ? 1 : -1)); } });
addEventListener('pointercancel', () => { sx = null; });
rail.addEventListener('dragstart', (e) => e.preventDefault());
fr.forEach((e, j) => e.addEventListener('click', () => { if (!swiped) j === i ? open(j) : go(j); }));
$('.cap .prev').onclick = () => go(i - 1); $('.cap .next').onclick = () => go(i + 1); $('.go').onclick = () => open(i);
}
addEventListener('resize', () => { lay(); if (dlg.open) size(); });

/* viewer */
const dlg = $('dialog'), bx = $('.bx'), st = $('.stage'), sh = $('.sh'), gl = $('.gl');
let ry = -28, rx = 5, sc = 1, raf = 0, drag = null, big = false, back = null;
function paint() {
  bx.style.transform = `translate(-50%,-50%) scale(${sc}) rotateX(${rx}deg) rotateY(${ry}deg)`;
  const a = ry * Math.PI / 180; gl.style.backgroundPosition = 50 - Math.sin(a) * 85 + '% 0'; sh.style.transform = `translateX(-50%) scaleX(${0.22 + 0.78 * Math.abs(Math.cos(a))})`;
}
function glide(y, x, s) {
  cancelAnimationFrame(raf);
  if (mq.matches) { ry = y; rx = x; sc = s; paint(); return; }
  const a = [ry, rx, sc], t0 = performance.now();
  const f = (t) => { const p = Math.min(1, Math.max(0, (t - t0) / 900)), e = 1 - (1 - p) ** 3; ry = a[0] + (y - a[0]) * e; rx = a[1] + (x - a[1]) * e; sc = a[2] + (s - a[2]) * e; paint(); if (p < 1) raf = requestAnimationFrame(f); };
  raf = requestAnimationFrame(f);
}
function size() { bx.style.setProperty('--W2', bx.offsetWidth / 2 + 'px'); bx.style.setProperty('--H2', bx.offsetHeight / 2 + 'px'); sh.style.width = bx.offsetWidth + 'px'; }
function show(j) {
  const w = W[i = (j % n + n) % n];
  bx.className = 'fr bx ' + w.frame; bx.style.setProperty('--r', w.r); bx.setAttribute('aria-label', w.alt);
  const im = $('.ft img'); im.src = w.src; im.srcset = w.set; im.alt = w.alt;
  $('.bk b').textContent = w.name; $('.bk span').textContent = w.line; $('.pn h2').textContent = w.name; $('.pn .d').textContent = w.line;
  box($('.pn .box'), w); comments();
  $$('.ts button').forEach((b, k) => { k === i ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current'); if (k === i && dlg.open) { const p = b.parentNode, d = b.getBoundingClientRect(), q = p.getBoundingClientRect(); p.scrollBy({ left: d.left + d.width / 2 - q.left - q.width / 2 }); } });
  big = false; $('.zoom').textContent = 'להתקרב'; lay(); size(); sc = 1; rx = 5; ry = mq.matches ? -28 : -75; glide(-28, 5, 1);
}
function open(j) { back = document.activeElement; dlg.showModal(); document.documentElement.style.overflow = 'hidden'; show(j); }
dlg.addEventListener('close', () => { cancelAnimationFrame(raf); document.documentElement.style.overflow = ''; if (back) back.focus({ preventScroll: true }); });
$('.shut').onclick = () => dlg.close(); $('.th .prev').onclick = () => show(i - 1); $('.th .next').onclick = () => show(i + 1);
$('.flip').onclick = () => glide(Math.round((ry + 28) / 180) * 180 + 180 - 28, 5, sc);
$('.zoom').onclick = () => { big = !big; $('.zoom').textContent = big ? 'להתרחק' : 'להתקרב'; const h = Math.round(ry / 180) * 180; big ? glide(h, 0, Math.max(1, Math.min(1.5, st.clientHeight / bx.offsetHeight, st.clientWidth / bx.offsetWidth))) : glide(h - 28, 5, 1); };
st.addEventListener('pointerdown', (e) => { cancelAnimationFrame(raf); drag = { x: e.clientX, y: e.clientY, v: 0 }; st.setPointerCapture(e.pointerId); });
st.addEventListener('pointermove', (e) => { if (!drag) return; drag.v = (e.clientX - drag.x) * 0.45; ry += drag.v; rx = Math.max(-28, Math.min(28, rx - (e.clientY - drag.y) * 0.25)); drag.x = e.clientX; drag.y = e.clientY; paint(); });
const end = () => { if (!drag) return; let v = drag.v; drag = null; if (mq.matches) return; const f = () => { v *= 0.9; ry += v; paint(); if (Math.abs(v) > 0.05) raf = requestAnimationFrame(f); }; f(); };
st.addEventListener('pointerup', end); st.addEventListener('pointercancel', end); st.addEventListener('dragstart', (e) => e.preventDefault());
dlg.addEventListener('keydown', (e) => { if (e.target.closest('form')) return; if (e.key === 'ArrowLeft') show(i + 1); else if (e.key === 'ArrowRight') show(i - 1); });
W.forEach((w, j) => { const b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', w.alt); const m = new Image(); m.loading = 'lazy'; m.alt = ''; m.src = w.small; b.append(m); b.onclick = () => show(j); $('.ts').append(b); });

/* comments */
const cm = $('.cm'), cu = cm && cm.dataset.url;
let all = null, asked = false;
function comments() {
  if (!cm) return;
  if (!asked) { asked = true; if (cu) fetch(cu).then((r) => r.json()).then((d) => { all = d; comments(); }, () => { all = {}; comments(); }); else all = {}; }
  const l = $('.cl', cm), key = W[i].key, c = (all && all[key]) || []; l.textContent = '';
  c.forEach((x) => { const li = document.createElement('li'), b = document.createElement('b'), s = document.createElement('span'), p = document.createElement('p'); b.textContent = x.n; s.textContent = x.d; p.textContent = x.t; li.append(b, s, p); l.append(li); });
  $('.cn', cm).textContent = !all ? 'טוענים תגובות.' : c.length ? '' : 'עוד אין תגובות. אפשר לכתוב את הראשונה.';
  $('.tocm').textContent = c.length ? `תגובות (${c.length})` : 'לכתוב תגובה'; $('.cs', cm).textContent = '';
}
if (cm) {
  $('.tocm').onclick = () => cm.scrollIntoView({ behavior: mq.matches ? 'auto' : 'smooth' });
  const f = $('form', cm), s = $('.cs', cm), b = $('button', f);
  f.addEventListener('submit', (e) => {
    e.preventDefault(); const key = W[i].key, n = f.n.value.trim(), t = f.t.value.trim();
    if (!n || !t) { s.textContent = 'צריך למלא שם ותגובה.'; return; }
    if (/https?:|www\.|\.(com|net|ru|xyz|info|co)\b/i.test(n + ' ' + t)) { s.textContent = 'אי אפשר לשלוח קישורים בתגובה.'; return; }
    const done = () => { b.disabled = false; all = all || {}; (all[key] = all[key] || []).push({ n, t, d: now.toLocaleDateString('he-IL') }); f.t.value = ''; if (W[i].key === key) { comments(); s.textContent = 'תודה! התגובה שלכם מופיעה באתר.'; } };
    const bad = (m) => { b.disabled = false; s.textContent = m || 'התגובה לא נשלחה. נסו שוב בעוד רגע.'; };
    b.disabled = true; s.textContent = 'שולחים.';
    if (!cu) { done(); s.textContent = 'זו תצוגה מקדימה: התגובה לא נשמרה.'; return; }
    fetch(cu, { method: 'POST', body: JSON.stringify({ w: key, n, t, h: f.site.value }) }).then((r) => r.json()).then((d) => d.ok ? done() : bad(d.m), () => bad());
  });
}

/* message boxes */
function box(el, w) { el.classList.toggle('via', !w.ig); $('h3', el).textContent = w.ig ? 'לדבר עם ' + w.name : 'רוצים לשאול על היצירה?'; $('.m', el).textContent = w.msg; const c = $('.cta', el); c.href = w.dm; c.textContent = w.ig ? 'לשלוח הודעה באינסטגרם' : 'לפנות לאיגוד'; $('.ok', el).textContent = ''; const p = $('.pf', el); p.href = w.profile; $('.pn1', p).textContent = w.name; $('.hd', p).textContent = w.ig ? '@' + w.ig : ''; }
$$('.box').forEach((el) => $('.cta', el).addEventListener('click', () => {
  const t = $('.m', el).textContent, ok = $('.ok', el), no = () => { ok.textContent = 'ההעתקה לא עבדה. סמנו את ההודעה והעתיקו אותה ידנית.'; };
  try { navigator.clipboard.writeText(t).then(() => { ok.textContent = "ההודעה הועתקה. מדביקים אותה בצ'אט שנפתח."; }, no); } catch (e) { no(); }
}));

/* search */
const norm = (s) => s.toLowerCase().replace(/['"\u05f3\u05f4\u2019\u2018`().,]/g, '').replace(/[-_\u05be\u2013]/g, ' ').replace(/ך/g, 'כ').replace(/ם/g, 'מ').replace(/ן/g, 'נ').replace(/ף/g, 'פ').replace(/ץ/g, 'צ').replace(/\s+/g, ' ').trim();
const mq2 = matchMedia('(prefers-reduced-motion: reduce)'), fm = $('.find'), qi = fm && $('input', fm); let dom = '';
function sift() {
  const t = qi && !('home' in fm.dataset) ? norm(qi.value) : '', p = t ? t.split(' ') : []; let c = 0;
  $$('.grid li').forEach((l) => { const s = norm(l.dataset.n), ok = p.every((x) => s.includes(x)) && (!dom || l.dataset.k.split(',').includes(dom)); l.hidden = !ok; c += ok; });
  if (qi && !('home' in fm.dataset)) $('.fs', fm).textContent = !t ? '' : !c ? 'לא מצאנו אמן בשם הזה. נסו רק שם פרטי או רק שם משפחה.' : c === 1 ? 'נמצאה תוצאה אחת.' : `נמצאו ${c} תוצאות.`;
}
if (fm) {
  const xb = $('.x', fm), xs = () => { xb.hidden = !qi.value; }, top = () => scrollTo({ top: fm.getBoundingClientRect().top + scrollY - 18, behavior: mq2.matches ? 'auto' : 'smooth' });
  xb.onclick = () => { qi.value = ''; xs(); sift(); qi.focus(); }; qi.addEventListener('input', xs);
  if ('home' in fm.dataset) fm.onsubmit = (e) => { e.preventDefault(); if (qi.value.trim()) location.href = fm.dataset.go + '#q=' + encodeURIComponent(qi.value.trim()); else qi.focus(); };
  else {
    qi.oninput = sift; fm.onsubmit = (e) => { e.preventDefault(); sift(); qi.blur(); if (qi.value.trim()) top(); };
    const h = () => { if (location.hash.startsWith('#q=')) { try { qi.value = decodeURIComponent(location.hash.slice(3)); } catch (e) { return; } xs(); sift(); top(); } };
    h(); addEventListener('hashchange', h);
  }
}

/* artists grid */
$$('[data-open]').forEach((b) => { b.onclick = () => open(+b.dataset.open); });
$$('.flt button').forEach((b) => { b.onclick = () => { $$('.flt button').forEach((x) => x.setAttribute('aria-pressed', x === b)); dom = b.value; if (qi) { sift(); } }; });
if (rail) lay();
if (document.fonts) document.fonts.ready.then(() => rail && lay());
})();
