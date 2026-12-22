const { chromium } = require('playwright'), fs = require('fs'), D = __dirname
const R = '#ff6b6b', G = '#ffc04d', V = '#3ddc97', JON = '#e0a072', MOD = '#a78bfa', RVC = '#5cc8ff'
const css = `
*{box-sizing:border-box;margin:0}body{width:444px;background:#0d0e12;font:15px/1.4 Inter,sans-serif;color:#f2f3f7;-webkit-font-smoothing:antialiased}
.et{padding:12px 20px;font-weight:700;font-size:16px;color:#fff;background:#2f7d4f}.et small{display:block;font-weight:500;font-size:13px;opacity:.92}
.p{padding:22px 20px 18px}.hero{display:flex;align-items:center;gap:20px}.ring{position:relative;width:112px;height:112px;flex:none}.ring svg{display:block;overflow:visible}
.ring b{position:absolute;inset:0;display:grid;place-items:center;font-size:42px;font-weight:650;letter-spacing:-1px;line-height:1}
h1{font-size:19px;font-weight:650;letter-spacing:-.2px;margin-bottom:8px}.leg{display:flex;align-items:center;gap:9px;height:23px;font-size:14px;color:#a9acb8}.leg b{width:12px;font-weight:650;font-variant-numeric:tabular-nums}
.chips{display:flex;gap:8px;margin-top:20px}.chip{display:flex;align-items:center;gap:7px;height:30px;padding:0 12px;border-radius:15px;border:1px solid #282a33;font-size:13px;font-weight:500;color:#b9bcc8}.chip.on{background:#f2f3f7;border-color:#f2f3f7;color:#0d0e12}.dot{width:7px;height:7px;border-radius:50%;flex:none}
.sec{margin-top:24px}.tit{display:flex;align-items:center;gap:12px;font-size:13px;font-weight:600;margin-bottom:10px}.tit i{flex:1;height:1px;background:#23252d}
.card{position:relative;border:1px solid #262832;border-radius:14px;background:#15161c;padding:14px 16px;margin-top:8px}.card.u{border-color:#6b2f35;background:#1d1418}
.t{font-weight:600;font-size:15px;line-height:1.35}.t+.t,.due{margin-top:10px;padding-top:10px;border-top:1px solid #262832}
.m{display:flex;align-items:center;gap:8px;margin-top:8px;font-size:13px;color:#8d909d}.m .k{margin-left:auto}
.lav{display:flex;align-items:center;gap:10px;height:34px;font-size:14px}.lav .n{font-weight:600;white-space:nowrap}.lav .c{color:#8d909d;white-space:nowrap}.lav .k{margin-left:auto;font-size:13px;color:#8d909d}
.gr{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:26px}.q{border:1px solid #22242c;border-radius:12px;padding:10px 0;text-align:center;font-size:12px;color:#8d909d}.q b{display:block;font-size:18px;font-weight:600;color:#d6d8e0;line-height:1.3}
.cer{display:flex;align-items:center;gap:10px;height:42px;border:1px solid #22242c;border-radius:12px;margin-top:8px;padding:0 14px;font-size:14px;color:#8d909d}
.pie{display:flex;justify-content:space-between;font-size:12px;color:#6d707c;margin-top:14px}
.txt{font-size:14px;color:#c6c8d2;margin-top:12px}.sc{display:flex;align-items:center;gap:12px;min-height:40px;padding:8px 14px;border-radius:10px;border:1px solid #2d2f3a;background:#1b1d24;margin-top:8px;font-size:14px}.sc b{color:${G};width:10px;flex:none;font-weight:650}.sc em{margin-left:auto;font-style:normal;font-size:12px;color:#8d909d}
.btns{display:flex;gap:8px;margin-top:14px}.b{height:36px;padding:0 15px;border-radius:10px;border:1px solid #2d2f3a;font-size:13px;font-weight:600;display:grid;place-items:center;color:#d6d8e0}.b.pr{background:#f2f3f7;border-color:#f2f3f7;color:#0d0e12}
`
const arco = (da, a, c) => { const r = 48, p = x => [56 + r * Math.sin(x * 2 * Math.PI), 56 - r * Math.cos(x * 2 * Math.PI)], [x, y] = p(da), [w, z] = p(a); const d = `M${x} ${y}A${r} ${r} 0 ${a - da > .5 ? 1 : 0} 1 ${w} ${z}`; return `<path d="${d}" stroke="${c}" stroke-width=7 opacity=.55 filter="url(#b)"/><path d="${d}" stroke="${c}" stroke-width=5 />` }
const ring = `<div class=ring><svg width=112 height=112 viewBox="0 0 112 112" fill=none stroke-linecap=round><defs><filter id=b x=-50% y=-50% width=200% height=200%><feGaussianBlur stdDeviation=5 /></filter></defs><circle cx=56 cy=56 r=48 stroke="#1d1f27" stroke-width=5 />${arco(.03, .22, R)}${arco(.28, .97, G)}</svg><b>4</b></div>`
const leg = (c, n, t) => `<div class=leg><b style="color:${c}">${n}</b>${t}</div>`, tit = (c, t) => `<div class=tit style="color:${c}">${t}<i></i></div>`
const m = (dot, chi, k, c = '') => `<div class=m><i class=dot style="background:${dot}"></i>${chi}<span class=k style="${c && 'color:' + c}">${k}</span></div>`
const Q1 = 'Disattivare una persona: cosa succede ai suoi ordini?', Q2 = 'Le foto della versione nuova vanno bene?'
const lav = (dot, n, c, k) => `<div class=lav><i class=dot style="background:${dot}"></i><span class=n>${n}</span><span class=c>${c}</span><span class=k>${k}</span></div>`
const vecchia = `<div class=card><div class=t>Carica il file di prova, solo dal computer</div>${m(MOD, 'Principale r27', 'da 6 giorni', G)}</div>`
const A = `<div class=et>DOPO · NUOVA<small>Disegno con dati di esempio, non è ancora il pannello vero</small></div><div class=p>
<div class=hero>${ring}<div><h1>cose ti aspettano</h1>${leg(R, 1, 'da fare adesso')}${leg(G, 3, 'ti chiedono')}${leg(V, 2, 'chat al lavoro')}</div></div>
<div class=chips><div class="chip on">Tutti</div><div class=chip><i class=dot style="background:${JON}"></i>Jona 2</div><div class=chip><i class=dot style="background:${MOD}"></i>Mod Claude 2</div><div class=chip><i class=dot style="background:${RVC}"></i>RVC</div></div>
<div class=sec>${tit(R, 'Adesso')}<div class="card u"><div class=t>La chat dei video è ferma: va riavviata</div>${m(MOD, 'Leggi-video', 'da 3 ore')}</div></div>
<div class=sec>${tit(G, 'Ti chiedono')}<div class=card><div class=t>${Q1}</div><div class=t>${Q2}</div>${m(JON, 'Main r9 · ferma finché rispondi', 'da 2 ore')}</div>${vecchia}</div>
<div class=sec>${tit(V, 'Al lavoro')}${lav(MOD, 'Casa del Kit r42', 'pannello pubblico', 'ora')}${lav(RVC, 'Concierge r10', 'prove della versione', '4 min')}</div>
<div class=gr>${[[1, 'Da provare'], [2, 'Più tardi'], [12, 'Fatte'], [3, 'Forse perse']].map(([n, t]) => `<div class=q><b>${n}</b>${t}</div>`).join('')}</div>
<div class=cer><svg width=15 height=15 viewBox="0 0 15 15" fill=none stroke="#8d909d" stroke-width=1.6 stroke-linecap=round><circle cx=6.5 cy=6.5 r=4.7 /><path d="M10.2 10.2L13.5 13.5"/></svg>Cerca fra 214 chat</div>
<div class=pie><span>Aggiornato ora</span><span>v0.12.0</span></div></div>`
const sc = (n, t, e = '') => `<div class=sc><b>${n}</b><span>${t}</span><em>${e}</em></div>`
const B = `<div class=et>DOPO · NUOVA, dopo un clic sulla scheda<small>La scheda si apre: ogni scelta è un tasto</small></div><div class=p>${tit(G, 'Ti chiedono')}<div class=card><div class=t>${Q1}</div>${m(JON, 'Main r9 · ferma finché rispondi', 'da 2 ore')}<div class=txt>Quando una persona lascia il lavoro, i suoi ordini restano nello storico.</div>${sc(1, 'Restano col suo nome', 'consiglio')}${sc(2, 'Passano a chi gestisce')}${sc(3, 'Decido volta per volta')}<div class=btns><div class="b pr">Apri la chat</div><div class=b>Fatto</div><div class=b>Più tardi</div></div><div class="t due" style="margin-top:16px;padding-top:14px">${Q2}</div></div>${vecchia}</div>`
;(async () => {
  const b = await chromium.launch(), out = {}
  for (const [n, h] of Object.entries({ 'f1-nuovo': A, 'f2-aperta': B })) {
    const p = await b.newPage({ viewport: { width: 444, height: 400 }, deviceScaleFactor: 2 }); await p.setContent(`<!doctype html><meta charset=utf-8><style>${css}</style>${h}`); await p.evaluate(() => document.fonts.ready)
    out[n] = await p.evaluate(() => [document.body.scrollHeight, document.documentElement.scrollWidth]); fs.writeFileSync(`${D}/${n}.html`, await p.content()); await p.screenshot({ path: `${D}/${n}.png`, fullPage: true }); await p.close()
  }
  console.log(JSON.stringify(out)); await b.close()
})()
