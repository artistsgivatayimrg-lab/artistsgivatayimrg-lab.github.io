(() => {
const m = document.querySelector('.del'), s = m.querySelector('.ds'), q = m.querySelector('blockquote'), b = m.querySelector('button');
const [id, k] = location.hash.slice(1).split('.');
const ask = (o) => fetch(m.dataset.url, { method: 'POST', body: JSON.stringify(o) }).then((r) => r.json());
const say = (t) => { s.textContent = t; };
if (!id || !k) { say('פותחים את העמוד הזה מהקישור במייל.'); return; }
ask({ show: id, k }).then((d) => {
  if (!d.ok) { say('התגובה לא נמצאה.'); return; }
  q.querySelector('b').textContent = d.n; q.querySelector('p').textContent = d.t; q.hidden = false;
  if (!d.live) { say('התגובה כבר נמחקה מהאתר.'); return; }
  say('למחוק את התגובה הזאת?'); b.hidden = false;
}, () => say('אין חיבור כרגע. טענו את העמוד מחדש.'));
b.onclick = () => { b.disabled = true; say('מוחקים.'); ask({ del: id, k }).then((d) => { if (!d.ok) throw 0; b.hidden = true; say('התגובה נמחקה מהאתר.'); }).catch(() => { b.disabled = false; say('המחיקה לא עבדה. נסו שוב.'); }); };
})();
