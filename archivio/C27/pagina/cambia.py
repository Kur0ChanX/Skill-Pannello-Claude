import sys
d='/tmp/claude-0/s/221577547265/scratchpad/pagina/'
t=open(d+'oggi.html',encoding='utf-8').read()
def c(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
# --- struttura
i=t.index('  <div class="cima">'); j=t.index('</main>',i)
corpo=t[i:j]
def pezzo(ini,fine):
    a=corpo.index(ini); b=corpo.index(fine,a)+len(fine); return corpo[a:b]
quanto=pezzo('  <section class="quanto"','  </section>\n')
nonarr=pezzo('  <section class="nonarrivate"','</section>\n')
cerca=corpo[corpo.index('  <div class="cerca">'):corpo.index('  <section class="scegli"')]
scegli=pezzo('  <section class="scegli"','  </section>\n')
una=pezzo('  <section class="una"','</section>\n')
grafici=corpo[corpo.index('  <details class="grafici"'):corpo.index('  <details id="tutte">')]
tutte=corpo[corpo.index('  <details id="tutte">'):corpo.index('  <details id="altro">')]
altro=corpo[corpo.index('  <details id="altro">'):corpo.index('  <p class="piccolo">Ogni scheda')]
piede=corpo[corpo.index('  <p class="piccolo">Ogni scheda'):]
tutte=tutte.replace('<details id="tutte">','<div id="tutte">').replace('<summary id="tutte-tit">📋 Tutte le domande</summary>','<h2 id="tutte-tit">Tutte le domande</h2>')
k=tutte.rindex('</details>'); tutte=tutte[:k]+'</div>'+tutte[k+10:]
altro=altro.replace('<details id="altro">\n  <summary>Altro: avanzamento, superate, idee</summary>','<div id="altro">'); k=altro.rindex('</details>'); altro=altro[:k]+'</div>'+altro[k+10:]
ICO={'adesso':'<path d="M5 12.5l4.2 4.2L19 7"/>','elenco':'<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/>','app':'<path d="M5 20v-7M12 20V5M19 20v-10"/>','altro':'<path d="M5 12h.01M12 12h.01M19 12h.01"/>'}
voci=[('adesso','Adesso'),('elenco','Elenco'),('app','Le app'),('altro','Altro')]
nav='  <nav id="linguette" aria-label="Parti della pagina">'+''.join(f'<button type="button" data-v="{k}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICO[k]}</svg><span>{n}</span></button>' for k,n in voci)+'</nav>\n'
nuovo=('  <div class="lato">\n  <div class="cima"><h1>Da fare per te</h1><p id="riassunto">Leggo…</p><div id="numeri" hidden></div></div>\n'+nav+scegli.replace('  <section class="scegli"','  <section class="scegli"')+'  </div>\n'
 '  <p id="errore" hidden></p>\n'
 '  <div class="p-adesso">\n'+nonarr+una+'  </div>\n'
 '  <div class="p-elenco">\n'+cerca+tutte+'  </div>\n'
 '  <div class="p-app">\n'+quanto+grafici+'  </div>\n'
 '  <div class="p-altro">\n'+altro+piede+'  </div>\n')
t=t[:i]+nuovo+t[j:]
# --- controlli: li fa Claude, fuori dal conto
c("const vistaDi = s => (s.stato === 'aperta' ? 'aperte'","const vistaDi = s => (s.stato === 'aperta' ? (s.tipo === 'controllo' ? 'controlli' : 'aperte')")
c("const perVista = { aperte: [], verifica: []","const perVista = { aperte: [], controlli: [], verifica: []")
c("['verifica', 'Da verificare · ' + perVista.verifica.length], ['sospese'","['controlli', 'Li controlla Claude · ' + perVista.controlli.length], ['verifica', 'Da verificare · ' + perVista.verifica.length], ['sospese'")
# --- gruppi e frase in cima
c("function scheda(s, ora) {","""// 26/12 (C27): tre gruppi. «Ferma un lavoro» solo se è vero: «Niente: il resto va avanti» non ferma niente.
const fermaDavvero = s => !!s.blocca && !/^(niente|nulla|false|none|no\\b)/i.test(s.blocca.trim());
const vecchia = (s, ora) => ora - Date.parse(s.nata) > 14 * GIORNO;
const GRUPPI = ['Fermano un lavoro', 'Da decidere', 'Quando vuoi'];
const gruppoDi = (s, ora) => (s.priorita === 1 || (fermaDavvero(s) && s.priorita !== 3) ? 0 : s.tipo !== 'decisiva' && (s.priorita === 3 || vecchia(s, ora)) ? 2 : 1);
let vistaPagina = 'adesso';
function mostra(v) {
  vistaPagina = v;
  document.body.dataset.v = v;
  for (const b of el('linguette').children) { if (b.dataset.v === v) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); }
  window.scrollTo(0, 0);
  disegna(true);
}
function scheda(s, ora) {""")
c("testa.addEventListener('click', () => { if (aperta) stato.aperte.delete(s.id); else stato.aperte.add(s.id); disegna(true); });",
  "const subito = !stato.trova && scelte.vista !== 'risposte' && !!vistaDi(s) && s.stato !== 'risposta';\n  if (stato.fissa === s.id) li.classList.add('scelta-ora');\n  testa.addEventListener('click', () => { if (subito) { stato.fissa = s.id; mostra('adesso'); return; } if (aperta) stato.aperte.delete(s.id); else stato.aperte.add(s.id); disegna(true); });")
c("if (Number.isFinite(q)) meta.append(nodo('span', s.stato === 'aperta' && ora - q > 2 * GIORNO ? 'tardi' : '', 'chiesta ' + fa(q, ora)));",
  "if (Number.isFinite(q)) meta.append(nodo('span', '', fa(q, ora)));\n  if (s.stato === 'aperta' && s.tipo !== 'controllo' && vecchia(s, ora)) meta.append(nodo('span', 'bollino tenue', 'forse superata'));")
c("if (s.chat.titolo || s.catena) meta.append(nodo('span', '', s.chat.titolo || s.catena));","")
c("if (s.blocca) corpo.append(","if (fermaDavvero(s)) corpo.append(")
a=t.index("  el('riassunto').textContent = !stato.schedeLette"); b=t.index(";\n",a)+2
t=t[:a]+"""  const fermano = perVista.aperte.filter(s => gruppoDi(s, ora) === 0).length;
  el('riassunto').textContent = !stato.schedeLette ? 'Leggo…'
    : perVista.aperte.length ? perVista.aperte.length + (perVista.aperte.length === 1 ? ' cosa da decidere' : ' cose da decidere') + (fermano ? ', ' + fermano + (fermano === 1 ? ' ferma un lavoro' : ' fermano un lavoro') : '')
      : 'Niente ti aspetta.';
"""+t[b:]
c("na.replaceChildren(nodo('h2', '', '⚠️ '","const naD = nodo('details'); naD.open = !!stato.naAperta; naD.addEventListener('toggle', () => { stato.naAperta = naD.open; });\n    na.replaceChildren(naD); naD.append(nodo('summary', '', '⚠️ '")
# --- ordine per gruppo, domanda fissata, titoli dei gruppi nella lista
c("const ORD = { importanza: (a, b) => peso(a)","const ORD = { importanza: (a, b) => gruppoDi(a, ora) - gruppoDi(b, ora) || peso(a)")
c("const ora1 = restano[0] || fila[0];","const ora1 = fila.find(s => s.id === stato.fissa) || restano[0] || fila[0];\n  stato.fissa = ora1 ? ora1.id : '';")
c("null, () => { stato.saltate.add(ora1.id);","null, () => { stato.saltate.add(ora1.id); stato.fissa = '';")
c("nodo('b', '', 'Domanda ' + (fila.indexOf(ora1) + 1) + ' di ' + fila.length + (scelto ? ' · ' + nome(scelto) : '')), nodo('span', 'nota', 'Rispondi, e arriva la prossima.')",
  "nodo('b', '', (scelte.vista === 'aperte' ? GRUPPI[gruppoDi(ora1, ora)] : 'Scheda')), nodo('span', 'nota', (fila.indexOf(ora1) + 1) + ' di ' + fila.length)")
c("(scelte.vista === 'risposte' ? '📋 Risposte date' : '📋 Le altre') + ' · ' + Math.max(0, filtrate.length - (ora1 && fila.includes(ora1) ? 1 : 0))","({ aperte: 'Tutte le domande', controlli: 'Li controlla Claude', verifica: 'Da verificare', sospese: 'In sospeso', risposte: 'Risposte date' })[scelte.vista] + ' · ' + filtrate.length")
c("if (ws.length) el('tutte').open = true; // cercando, la lista si apre da sola","")
c(": filtrate.filter(s => s !== ora1);",": filtrate;")
c("el('schede').replaceChildren(...lista.map(s => scheda(s, ora)));","""const aGruppi = !ws.length && scelte.vista === 'aperte' && scelte.ordine === 'importanza';
  el('schede').replaceChildren(...lista.flatMap((s, i) => {
    const g = aGruppi ? gruppoDi(s, ora) : -1;
    const nuovo = aGruppi && (i === 0 || gruppoDi(lista[i - 1], ora) !== g);
    return nuovo ? [nodo('li', 'capo', GRUPPI[g] + ' · ' + lista.filter(x => gruppoDi(x, ora) === g).length), scheda(s, ora)] : [scheda(s, ora)];
  }));""")
c("  scelte = { ...scelte, vista: 'aperte', progetto: '', tipo: '' };\n  stato.aperte.add(s.id);\n  disegna(true);\n  const n = [...el('schede').children].find(li => li.dataset.id === s.id);\n  if (n) n.scrollIntoView({ behavior: 'smooth', block: 'start' });\n",
  "  scelte = { ...scelte, vista: 'aperte', progetto: '', tipo: '' };\n  stato.fissa = s.id;\n  mostra('adesso');\n")
c("  c.value = s.id;\n  stato.trova = s.id;\n  stato.aperte.add(s.id);\n  disegna(true);","  c.value = s.id;\n  stato.trova = s.id;\n  stato.aperte.add(s.id);\n  mostra('elenco');")
c("if (id) stato.aperte.add(id); disegna(true); const n = id &&","if (id) { stato.aperte.add(id); stato.fissa = id; } mostra(av.vista === 'risposte' ? 'elenco' : 'adesso'); const n = id && av.vista === 'risposte' &&")
# --- linguette e tastiera
c("// ── avvio: una sottoscrizione","""// ── linguette e tastiera (dal computer: 1-4 sceglie, Invio manda, freccia destra salta) ──
for (const b of el('linguette').children) b.addEventListener('click', () => mostra(b.dataset.v));
document.body.dataset.v = 'adesso';
el('linguette').firstElementChild.setAttribute('aria-current', 'page');
document.addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) && e.target.type !== 'radio') return;
  const u = el('una'); if (u.hidden || !u.offsetParent) return;
  if (/^[1-8]$/.test(e.key)) { const r = u.querySelector('.scelta input[value="' + e.key + '"]'); if (r) { e.preventDefault(); r.checked = true; r.dispatchEvent(new Event('change')); r.focus(); } }
  else if (e.key === 'Enter' && e.target.type === 'radio') { const f = u.querySelector('.tasti .forte'); if (f && !f.disabled) { e.preventDefault(); f.click(); } }
  else if (e.key === 'ArrowRight' && e.target.type !== 'radio') { const f = u.querySelector('.una-testa button'); if (f) f.click(); }
});

// ── avvio: una sottoscrizione""")
c("if (s.priorita === 1 && li.className === 'blocca')","if (s.priorita === 1 && li.classList.contains('blocca'))")
c("const principale = s.scelte.length ? 'Invia risposta' : s.tipo === 'controllo' ? 'Ho guardato: invia' : 'Fatto: invia';","const principale = s.scelte.length ? 'Invia risposta' : s.tipo === 'controllo' ? 'Ho guardato: invia' : 'Fatto: invia';\n    t.classList.add('risposta');")
c("t.append(tasto('Rispondo dopo', null, () => sospendi(s)));","t.append(tasto('Dopo', null, () => sospendi(s)));")
# --- niente filtri invisibili: «Adesso» si apre sempre sulle domande, e un filtro acceso si vede e si toglie
c("['importanza', 'Più importanti prima'], ['numero', 'Per numero'], ['vecchie', 'Più vecchie prima'], ['nuove', 'Più nuove prima']","['importanza', 'Importanti'], ['numero', 'Per numero'], ['vecchie', 'Più vecchie'], ['nuove', 'Più nuove']")
c("// ── linguette e tastiera","scelte = { ...scelte, vista: 'aperte', prio: '' };\n// ── linguette e tastiera")
c("  el('tutte-tit').textContent =","""  if (!una.hidden && (scelte.vista !== 'aperte' || scelte.prio)) {
    const f = nodo('div', 'filtro-attivo');
    f.append(nodo('span', '', 'Vedi solo: ' + [scelte.vista !== 'aperte' ? { controlli: 'li controlla Claude', verifica: 'da verificare', sospese: 'in sospeso', risposte: 'risposte date (sono in «Elenco»)' }[scelte.vista] : '', { 1: 'bloccano', 2: 'normali', 3: 'poco urgenti' }[scelte.prio] || ''].filter(Boolean).join(', ')),
      tasto('Torna a tutte', null, () => { stato.fissa = ''; scegli({ vista: 'aperte', prio: '' }); }));
    una.prepend(f);
  }
  el('tutte-tit').textContent =""")
# --- via la veste rimpicciolita: «Le app» ha una linguetta sua
via=[".quanto{padding:12px;",".quanto h2{font-size:1rem}",".q-trag{font-size:.78rem}",".q-parti{grid-template-columns:repeat(auto-fill,minmax(56px","@media(max-width:420px){.filtri2{grid-template-columns:repeat(3",".q-card{padding:7px 2px",".q-card .nome{font-size:.64rem",".q-card .nome .pallino{display:inline-block",".q-anello,.quanto .q-anello{width:52px",".q-anello .pct,.quanto .q-anello .pct{",".q-anello .pct small{display:none}",".q-card .su,.q-card .q-prove",".q-card .stima{font-size:.68rem",".q-card .q-tue,.q-card .q-pausa{",".q-leg{font-size:.7rem",".q-leg i{width:12px",".quanto details{padding-top:8px}",".quanto details>summary{font-size:.85rem}",".filtri2{gap:6px}",".filtri2 label{font-size:.7rem",".filtri2 select{min-height:36px","@media(min-width:561px){.q-parti{"]
righe=t.split('\n')
for v in via:
    k=[i for i,r in enumerate(righe) if r.startswith(v)]
    assert len(k)==1,(v,len(k)); del righe[k[0]]
t='\n'.join(righe)
c("<span>👤 = aspettano te</span>","")
c("const q = nodo('span', 'q-tue', '👤 ' + s.tue); q.title = s.tue + ' aspettano te'; sotto.append(q);","sotto.append(nodo('span', 'q-tue', '👤 ' + s.tue + (s.tue === 1 ? ' aspetta una tua prova' : ' aspettano una tua prova')));")
c("if (!p.pausa && p.aggiornato && ora - Date.parse(p.aggiornato) > 7 * GIORNO) sotto.append(nodo('span', 'tardi', 'numeri ' + fa(Date.parse(p.aggiornato), ora) + ': vecchi'));",
  "if (p.aggiornato) { const vecchi = !p.pausa && ora - Date.parse(p.aggiornato) > 7 * GIORNO; sotto.append(nodo('span', vecchi ? 'tardi' : '', 'Aggiornata ' + fa(Date.parse(p.aggiornato), ora) + (vecchi ? ': numeri vecchi' : ''))); }")
c("el('quanto-parti').replaceChildren(...av.parti.map(p => cartaParte(p, ora)));","""el('quanto-parti').replaceChildren(...av.parti.map(p => {
    const sc = nodo('div', 'q-scatola');
    sc.append(cartaParte(p, ora));
    const n = stato.schede.filter(s => s.progetto === p.progetto && vistaDi(s) === 'aperte').length;
    if (n) sc.append(tasto(n === 1 ? '1 domanda per te →' : n + ' domande per te →', null, () => { scelte = { ...scelte, vista: 'aperte', progetto: p.progetto, tipo: '', prio: '' }; stato.fissa = ''; mostra('adesso'); }, 'q-dom'));
    return sc;
  }));""")
i=t.index('<meta name="claude:search" content="'); j=t.index('">',i)
t=t[:i]+'<meta name="claude:search" content="Le domande di tutti i progetti in un posto solo. «Adesso»: una domanda alla volta, dalla più urgente, con scelte e consiglio. «Elenco»: tutte, si cercano per numero o parola. «Le app»: quanto manca per chiudere ogni app, un anello per app con la data dei numeri. «Altro»: idee, superate, andamento. Sul computer elenco e domanda affiancati.'+t[j:]
css=open('disposizione.css',encoding='utf-8').read()
c("</style>\n<link rel=\"stylesheet\"",css+"</style>\n<link rel=\"stylesheet\"")
open(d+'nuova.html','w',encoding='utf-8').write(t); print('scritta',len(t))
