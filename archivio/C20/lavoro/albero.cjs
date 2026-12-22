// Albero del pannello (ui.drawn(), dato dal codice VERO) → pagina → foto. Uso: node albero.cjs <uscita prova> <cartella> [larghezza]
const fs = require('fs'); const { chromium } = require('playwright')
const [, , fonte, dove, larga = '460'] = process.argv
const SP = { xs: 4, sm: 8, md: 12, lg: 16, xl: 24 }, CAR = { caption: 11, footnote: 12, body: 14, heading: 17, title: 21 }
const px = (v, oriz) => (v === undefined ? null : typeof v === 'number' ? v * (oriz ? 8 : 18) : SP[v] ?? 0)
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;')
const flex = v => ({ 'flex-start': 'flex-start', 'flex-end': 'flex-end' }[v] ?? v)
function html(n) {
  if (n === null || n === undefined || typeof n === 'boolean') return ''
  if (typeof n !== 'object') return esc(n)
  if (Array.isArray(n)) return n.map(html).join('')
  const p = n.props ?? {}, f = (n.children ?? []).map(html).join('')
  if (n.type === 'Box') {
    const s = ['display:flex', 'box-sizing:border-box', 'min-width:0', `flex-direction:${p.flexDirection ?? 'row'}`], r = (p.flexDirection ?? 'row') === 'row'
    if (p.gap !== undefined) s.push(`gap:${typeof p.gap === 'number' && p.gap < 1 ? 1 : px(p.gap, r)}px`)
    for (const [k, c, o] of [['padding', ['padding']], ['paddingX', ['padding-left', 'padding-right'], 1], ['paddingY', ['padding-top', 'padding-bottom']], ['paddingRight', ['padding-right'], 1], ['paddingBottom', ['padding-bottom']], ['marginTop', ['margin-top']]]) if (p[k] !== undefined) for (const x of c) s.push(`${x}:${px(p[k], o)}px`)
    if (p.width !== undefined) s.push(`width:${typeof p.width === 'number' ? p.width * 8 + 'px' : p.width}`)
    if (p.flexGrow !== undefined) s.push(`flex-grow:${p.flexGrow}`)
    if (p.flexShrink !== undefined) s.push(`flex-shrink:${p.flexShrink}`)
    if (p.flexWrap) s.push(`flex-wrap:${p.flexWrap}`)
    if (p.alignItems) s.push(`align-items:${flex(p.alignItems)}`)
    if (p.justifyContent) s.push(`justify-content:${flex(p.justifyContent)}`)
    if (p.backgroundColor) s.push(`background:${p.backgroundColor}`)
    if (p.borderStyle) s.push(`border:1px solid ${p.borderColor ?? '#888'}`, 'border-radius:8px')
    if (p.overflow) s.push(`overflow:${p.overflow}`)
    return `<div data-k="${esc(p.key ?? '')}" style="${s.join(';')}">${f}</div>`
  }
  if (n.type === 'Text' || n.type === 'Link') {
    const s = [`font-size:${CAR[p.size ?? 'body']}px`]
    if (n.type === 'Link') return `<a style="text-decoration:none;color:#9bb">${f || esc(p.label ?? p.href)}</a>`
    if (p.color) s.push(`color:${p.color}`)
    if (p.weight || p.bold) s.push(`font-weight:${{ regular: 400, medium: 500, semibold: 600, bold: 700 }[p.weight] ?? 700}`)
    if (p.tabular) s.push('font-variant-numeric:tabular-nums')
    if (/^truncate/.test(p.wrap ?? '')) s.push('white-space:nowrap', 'overflow:hidden', 'text-overflow:ellipsis', 'display:block', 'min-width:0')
    if (p.maxLines) s.push('display:-webkit-box', '-webkit-box-orient:vertical', `-webkit-line-clamp:${p.maxLines}`, 'overflow:hidden')
    return `<span style="${s.join(';')}">${f}</span>`
  }
  if (n.type === 'Svg') return `<span style="display:block;line-height:0;flex-shrink:0">${p.source}</span>`
  if (n.type === 'Button') return `<div data-b="${esc(p.key ?? '')}" style="min-width:0">${f || `<span style="font-size:13px">${esc(p.label)}</span>`}</div>`
  if (n.type === 'Input') return `<div style="border:1px solid #566074;border-radius:8px;padding:8px 12px;font-size:14px;color:#c3cad8">${esc(p.value || p.placeholder)}</div>`
  return `<i>[${n.type}]</i>${f}`
}
;(async () => {
  const b = await chromium.launch(), righe = fs.readFileSync(fonte, 'utf8').split('\n').filter(r => r.startsWith('ALBERO'))
  for (const r of righe) {
    const m = /^ALBERO ?([\w-]*) (\{.*)$/.exec(r); const nome = m[1] || 'pannello'
    const pg = await b.newPage({ viewport: { width: Number(larga), height: 800 }, deviceScaleFactor: 2 })
    await pg.setContent(`<body style="margin:0;font-family:Inter,'Liberation Sans',Arial,sans-serif;line-height:1.35">${html(JSON.parse(m[2]))}</body>`)
    await pg.screenshot({ path: `${dove}/${nome}.png`, fullPage: true }); fs.writeFileSync(`${dove}/${nome}.html`, await pg.content()); console.log(nome, await pg.evaluate(() => [document.body.scrollWidth, document.body.scrollHeight].join('x')))
  }
  await b.close()
})()
