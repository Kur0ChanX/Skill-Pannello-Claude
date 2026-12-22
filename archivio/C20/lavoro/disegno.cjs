const { chromium } = require('playwright')
const D = __dirname
const css = `
*{box-sizing:border-box;margin:0}body{width:430px;background:#262624;font:15px/1.4 Inter,'Noto Color Emoji',sans-serif;color:#f3f1ea}
.et{padding:12px 20px;font-weight:700;font-size:16px;color:#fff}.dopo{background:#2f7d4f}.prima{background:#6b6b68}
.et small{display:block;font-weight:500;font-size:13px;opacity:.9}
.p{padding:20px}.dim{color:#a5a29a}.r{display:flex;align-items:center}.sp{justify-content:space-between}
h1{font-size:23px;line-height:1.2;font-weight:700;letter-spacing:-.3px}
.sub{font-size:13px;color:#a5a29a;margin-top:4px}
.ico{width:32px;height:32px;border-radius:8px;background:#34332f;display:grid;place-items:center}
.chips{display:flex;gap:8px;margin:16px 0 24px}.chip{display:flex;align-items:center;gap:7px;height:30px;padding:0 11px;border-radius:15px;background:#34332f;font-size:13px;font-weight:500;color:#cfccc3}
.chip.on{background:#f3f1ea;color:#262624}.chip b{font-weight:600}.dot{width:8px;height:8px;border-radius:50%;flex:none}
.sec{margin-top:24px}.tit{display:flex;align-items:center;justify-content:space-between;font-size:13px;font-weight:600;margin-bottom:8px}
.card{display:flex;border-radius:10px;background:#302f2c;overflow:hidden;margin-top:8px}.band{width:4px;flex:none}
.in{padding:12px 14px;flex:1;min-width:0}.t{font-weight:600;font-size:15px;line-height:1.35}.t+.t{margin-top:9px;padding-top:9px;border-top:1px solid #403f3a}
.m{display:flex;align-items:center;gap:7px;margin-top:6px;font-size:13px;color:#a5a29a}.m .k{margin-left:auto}
.red{color:#ff8f82}.amb{color:#f0b95a}.gre{color:#7fcf9b}
.lav{display:flex;align-items:center;gap:9px;height:36px;font-size:14px}.lav .n{font-weight:600;white-space:nowrap}.lav .c{color:#a5a29a;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.lav .k{margin-left:auto;font-size:13px;color:#a5a29a;white-space:nowrap}
.cass{border-top:1px solid #3d3c38;margin-top:28px;padding-top:4px}.cs{display:flex;justify-content:space-between;align-items:center;height:40px;font-size:14px;border-bottom:1px solid #33322f}.cs span:last-child{color:#a5a29a;font-variant-numeric:tabular-nums}
.pie{font-size:12px;color:#85827a;margin-top:16px;display:flex;justify-content:space-between}
.txt{font-size:14px;color:#dedbd2;margin-top:10px}.sc{margin-top:8px;font-size:14px;display:flex;gap:9px}.sc b{color:#f0b95a;width:10px;flex:none}
.btns{display:flex;gap:8px;margin-top:14px}.b{height:34px;padding:0 13px;border-radius:8px;background:#403f3a;font-size:13px;font-weight:600;display:grid;place-items:center}.b.pr{background:#f3f1ea;color:#262624}
/* prima */
.v .b2{display:inline-block;padding:4px 10px;border-radius:7px;background:#403f3a;font-size:13px;margin:0 6px 6px 0}.v .b2.on{background:#f3f1ea;color:#262624}
.v .pl{font-size:13px;color:#cfccc3;margin-right:9px}.v a{color:#8ab4f8;font-size:14px}.v p{margin-bottom:2px;font-size:14.5px}.v .g{margin-top:14px}.v .rw{margin-bottom:10px}
`
const R = '#ff8f82', RVC = '#7fcf9b', JON = '#c99a6b', MOD = '#b49be8'
const card = (c, t, dot, chi, k, kc = '') => `<div class=card><div class=band style="background:${c}"></div><div class=in><div class=t>${t}</div><div class=m><i class=dot style="background:${dot}"></i>${chi}<span class="k ${kc}">${k}</span></div></div></div>`
const lav = (dot, n, c, k) => `<div class=lav><i class=dot style="background:${dot}"></i><span class=n>${n}</span><span class=c>${c}</span><span class=k>${k}</span></div>`
const testa = `<div class="r sp"><div><h1>4 cose ti aspettano</h1><div class=sub>1 è urgente · 2 chat lavorano</div></div><div class=ico><svg width=16 height=16 viewBox="0 0 16 16" fill=none stroke="#cfccc3" stroke-width=1.6 stroke-linecap=round><path d="M13 8a5 5 0 1 1-1.6-3.7M13 2v3h-3"/></svg></div></div>
<div class=chips><div class="chip on">Tutti <b>4</b></div><div class=chip><i class=dot style="background:${JON}"></i>Jona <b>2</b></div><div class=chip><i class=dot style="background:${MOD}"></i>Mod Claude <b>2</b></div><div class=chip><i class=dot style="background:${RVC}"></i>RVC</div></div>`
const urg = card(R, 'La chat dei video è ferma: va riavviata', MOD, 'Leggi-video', 'da 3 ore')
const Q1='Disattivare una persona: cosa succede ai suoi ordini?', Q2='Le foto della versione nuova vanno bene?'
const q12 = card('#f0b95a', Q1 + '</div><div class=t>' + Q2, JON, 'Main r9 · è ferma, aspetta te', 'da 2 ore')
const q3 = card('#f0b95a', 'Carica il file di prova, solo dal computer', MOD, 'Principale r27', 'da 6 giorni', 'amb')
const cass = [['Da provare', 1], ['Più tardi', 2], ['Fatte', 12], ['Forse perse', 3], ['Tutte le chat', 214]].map(([a, b]) => `<div class=cs><span>${a}</span><span>${b} &nbsp;›</span></div>`).join('')
const sotto = `<div class=sec><div class="tit gre"><span>Lavorano</span><span>2</span></div>${lav(MOD, 'Casa del Kit r42', 'pannello pubblico', 'ora')}${lav(RVC, 'Concierge r10', 'prove della versione', '4 min')}</div><div class=cass>${cass}</div><div class=pie><span>Aggiornato ora</span><span>v0.12.0</span></div>`
const A = `<div class="et dopo">DOPO · NUOVA<small>Disegno con dati di esempio, non è ancora il pannello vero</small></div><div class=p>${testa}
<div class=sec><div class="tit red"><span>Adesso</span><span>1</span></div>${urg}</div><div class=sec><div class="tit amb"><span>Ti chiedono</span><span>3</span></div>${q12}${q3}</div>${sotto}</div>`
const aperta = `<div class=card><div class=band style="background:#f0b95a"></div><div class=in><div class=t>${Q1}</div><div class=m><i class=dot style="background:${JON}"></i>Main r9 · è ferma, aspetta te<span class=k>da 2 ore</span></div>
<div class=txt>Quando una persona lascia il lavoro, i suoi ordini restano nello storico.</div><div class=sc><b>1</b><span>Restano col suo nome (consiglio)</span></div><div class=sc><b>2</b><span>Passano a chi gestisce</span></div><div class=sc><b>3</b><span>Decido volta per volta</span></div>
<div class=btns><div class="b pr">Apri la chat</div><div class=b>Fatto</div><div class=b>Più tardi</div></div><div class=t style="margin-top:16px;padding-top:12px;border-top:1px solid #403f3a">${Q2}</div></div></div>`
const B = `<div class="et dopo">DOPO · NUOVA, con una riga aperta<small>I tasti compaiono solo dove hai cliccato</small></div><div class=p><div class=sec style="margin-top:0"><div class="tit amb"><span>Ti chiedono</span><span>3</span></div>${aperta}${q3}</div></div>`
const vr = (i, t, chi, k, w) => `<div class=rw><p>${i} ${t}</p><span class=dim style="font-size:12.5px">&nbsp;&nbsp; ${chi[0]} ·</span> <a>${chi[1]}</a> <span style="font-size:12.5px" class="${w ? 'amb' : 'dim'}">${k}</span><br><span class=pl>&nbsp;&nbsp; ▾ leggi</span><span class=pl>✓ fatto</span><span class=pl>⏰ più tardi</span></div>`
const C = `<div class="et prima">PRIMA · VECCHIA<small>Com'è oggi, ricostruito dal codice con gli stessi dati</small></div><div class="p v"><div><span class="b2 on">Tutti · 214</span><span class=b2>🟩 RVC · 118</span><span class=b2>🟫 Jona-Ordini · 41</span><span class=b2>🟪 Skill-Pannello-Claude · 55</span><span class=pl>⟳ Aggiorna</span></div>
<div class=g><p class=red><b>⚠ Errori o bloccate: 1</b></p><p><span class=red>⚠ errore</span> <a>Prova vera leggi-video con Gemini</a> <span class=dim>3 h fa</span></p></div>
<div class=g><span class=pl>▾ Lavorano adesso · 2</span><p><span class=gre>▶ lavora</span> <a>🧩 📗 Casa del Kit r42 · pannello pubblico</a> <span class=dim>ora</span></p><p>&nbsp;&nbsp; Scrive il sì di Mario e prepara la copia</p><p><span class=gre>▶ lavora</span> <a>🛎️ 🟢 Concierge r10 · prove versione</a> <span class=dim>4 min fa</span></p></div>
<div class=g><span class=pl>▾ Da fare per te · 4</span><p class=amb>⏰ 1 aspetta da più di un giorno</p><div style="margin-top:8px"><span class=b2>▶ Una alla volta</span></div><div><span class="b2 on">Tutte · 4</span><span class=b2>❓ Domande · 2</span><span class=b2>👉 Passi · 2</span></div><div style="margin-bottom:8px"><span class=dim>Ordine </span><span class=b2>per urgenza ⌄</span></div>
${vr('❓', 'Disattivare una persona: cosa succede ai suoi ordini?', ['+1 · 🟫 Jona-Ordini', '👨🏻‍🍳 🟡 Main r9'], '2 h fa')}${vr('👉', 'La chat dei video è ferma: va riavviata', ['🟪 Skill-Pannello-Claude', 'Prova vera leggi-video…'], '3 h fa')}${vr('👉', 'Carica il file di prova, solo dal computer', ['🟪 Skill-Pannello-Claude', 'Principale r27'], '6 giorni fa', 1)}<span class=pl>▸ 🔎 Da provare · 1</span></div>
<div class=g><span class=pl>▸ 🕳 Forse perse · 3</span></div>
<div class=g><span class=pl>▾ Chat · 214</span><p><b>In cima: l'ultima di ogni catena</b></p><p><span class=dim>18/12 09:36</span> <a>🧩 📗 Casa del Kit r42</a> <span class=gre>▶ lavora</span> 📌</p><p><span class=dim>21/12 18:58</span> <a>👨🏻‍🍳 🟡 Main r9</a> <span class=amb>✋ aspetta te</span> 📌</p><p><b>Tutte, dalla più nuova</b></p><p><span class=dim>21/12 18:58</span> <a>👨🏻‍🍳 🟡 Main r9</a> <span class=amb>✋ aspetta te</span> 📌</p><p><span class=dim>18/12 09:36</span> <a>🧩 📗 Casa del Kit r42</a> <span class=gre>▶ lavora</span> 📌</p></div></div>`
;(async () => {
  const b = await chromium.launch(), out = {}
  for (const [n, h] of Object.entries({ '1-dopo': A, '2-dopo-aperta': B, '3-prima': C })) {
    const p = await b.newPage({ viewport: { width: 430, height: 400 }, deviceScaleFactor: 2 })
    await p.setContent(`<style>${css}</style>${h}`); await p.evaluate(() => document.fonts.ready)
    out[n] = await p.evaluate(() => [document.body.scrollHeight, document.documentElement.scrollWidth])
    require('fs').writeFileSync(`${D}/${n}.html`, '<!doctype html><meta charset=utf-8>' + await p.content()); await p.screenshot({ path: `${D}/${n}.png`, fullPage: true }); await p.close()
  }
  console.log(JSON.stringify(out)); await b.close()
})()
