#!/usr/bin/env python3
"""Prove di workflow-motore.py: ogni caso è un'entrata finta scritta in un file e passata all'hook con `< file`.
I copioni veri sono COPIE dei 3 del 13/12 (tools/copioni-workflow/). Il caso «metti» fa girare il copione riscritto in node con un
agent() finto che registra le opzioni. Uso: python3 -I test-workflow-motore.py"""
import json
import os
import subprocess
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, '..', '.claude', 'hooks', 'workflow-motore.py')
import tempfile
LAB = tempfile.mkdtemp(prefix='prova-workflow-motore-')
os.makedirs(os.path.join(LAB, 'proj', '.claude'), exist_ok=True)
os.makedirs(os.path.join(LAB, 'metti', '.claude'), exist_ok=True)
os.makedirs(os.path.join(LAB, 'spento', '.claude'), exist_ok=True)
json.dump({'workflow_motore': 'metti'}, open(os.path.join(LAB, 'metti', '.claude', 'progetto.json'), 'w'))
json.dump({'workflow_motore': 'spento'}, open(os.path.join(LAB, 'spento', '.claude', 'progetto.json'), 'w'))
COPIONI = os.path.join(QUI, 'copioni-workflow')
VERI = {k: open(os.path.join(COPIONI, f), encoding='utf-8').read() for k, f in
        [('audit', 'audit-kit-wf_41b0b070-92f.js'), ('c6', 'c6-correzioni-wf_54c46d30-a7d.js'),
         ('esp', 'esperimento-riassunto-prep-wf_d15de7db-a9c.js')]}


def trascrizione(nome, modello):
    p = os.path.join(LAB, nome + '.jsonl')
    with open(p, 'w') as f:
        f.write(json.dumps({'type': 'user', 'message': {'content': 'ultracode'}}) + '\n')
        f.write(json.dumps({'type': 'assistant', 'message': {'model': modello, 'content': []}}) + '\n')
        f.write(json.dumps({'type': 'assistant', 'isSidechain': True, 'message': {'model': 'claude-sonnet-5-5'}}) + '\n')
        f.write(json.dumps({'type': 'assistant', 'message': {'model': '<synthetic>'}}) + '\n')
    return p


FABLE = trascrizione('fable', 'claude-fable-5-2')
OPUS = trascrizione('opus', 'claude-opus-5-5')

PROVA = """export const meta = { name: 'prova', description: 'due agenti', phases: [{ title: 'A' }] }
const OPTS = { label: 'da-variabile' }
const nota = 'nel testo agent(x) non conta'
phase('A')
const a = await agent(`trova i file; agent( qui è testo ${nota}`, { label: 'senza' })
const b = await agent('pensa forte', { label: 'pensatore', model: 'fable', effort: 'max' })
const c = await agent('meccanico', { label: 'cerca', agentType: 'cercatore' })
const d = await agent('generico', { label: 'gen', agentType: 'general-purpose', effort: 'high' })
const e = await agent('opzioni in variabile', OPTS)
const f = await pipeline([1, 2], x => agent('pezzo ' + x, { phase: 'A', schema: { type: 'object', properties: {} } }))
return [a, b, c, d, e, f]
"""


def corri(nome, entrata):
    p = os.path.join(LAB, nome + '.in.json')
    with open(p, 'w') as f:
        f.write(entrata if isinstance(entrata, str) else json.dumps(entrata))
    with open(p) as f:
        r = subprocess.run([sys.executable, '-I', HOOK], stdin=f, capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, (nome, r.stderr)
    return json.loads(r.stdout)['hookSpecificOutput'] if r.stdout.strip() else None


def entra(script=None, path=None, tr=FABLE, liv='xhigh', cwd=os.path.join(LAB, 'proj'), tool='Workflow'):
    i = {'script': script} if script is not None else {'scriptPath': path}
    return {'tool_name': tool, 'tool_input': dict(i, args={'x': 1}), 'transcript_path': tr, 'cwd': cwd,
            'effort': {'level': liv}, 'hook_event_name': 'PreToolUse'}


ok = 0


def vero(cond, nome, x=None):
    global ok
    if not cond:
        print('ROSSA:', nome, json.dumps(x, ensure_ascii=False)[:600])
        sys.exit(1)
    ok += 1
    print('verde:', nome)


# 1-3. copioni veri del 13/12, chat su Fable a xhigh
r = corri('audit', entra(VERI['audit']))
vero(r and r['permissionDecision'] == 'deny' and 'riga 144: manca `model`' in r['permissionDecisionReason']
     and 'riga 148' not in r['permissionDecisionReason'], 'audit-kit: nega la fase Audit (riga 144), la Verifica con opus passa', r)
r = corri('c6', entra(VERI['c6']))
vero(r and 'riga 52: manca `model`' in r['permissionDecisionReason'], 'c6-correzioni: nega (effort sì, model no)', r)
r = corri('esp', entra(VERI['esp']))
vero(r and 'riga 41: manca `model`' in r['permissionDecisionReason'] and 'riga 65' not in r['permissionDecisionReason'],
     'esperimento: nega la riga 41, la 65 (opus) passa', r)
# 4. copione di prova: quali righe
r = corri('prova-fable', entra(PROVA))
mot = r and r['permissionDecisionReason']
vero(r and 'riga 5: manca `model`' in mot and 'riga 6' not in mot and 'riga 7' not in mot and 'riga 8: manca `model`' in mot
     and 'riga 9' not in mot and 'riga 10: manca `model`' in mot and 'riga 3' not in mot,
     'prova: senza motore e generico negati; fable scritto, cercatore, variabile e testo passano', r)
# 5. chat su Opus a xhigh: niente
vero(corri('prova-opus', entra(PROVA, tr=OPUS)) is None, 'chat su Opus, xhigh: passa')
# 6. chat su Opus a max: solo effort
r = corri('prova-opus-max', entra(PROVA, tr=OPUS, liv='max'))
mot = r and r['permissionDecisionReason']
vero(r and 'riga 5: manca `effort`' in mot and 'manca `model`' not in mot and 'e `model`' not in mot and 'riga 6' not in mot and 'riga 8' not in mot,
     'chat su Opus a max: chiede solo effort, effort scritto passa', r)
# 7. chat su Fable a max: entrambi
r = corri('prova-fable-max', entra(PROVA, liv='max'))
vero(r and 'riga 5: manca `effort` e `model`' in r['permissionDecisionReason'], 'Fable e max: chiede tutti e due', r)
# 8. scriptPath (14 lanci su 17 il 13/12)
p = os.path.join(LAB, 'audit-copia.js')
open(p, 'w', encoding='utf-8').write(VERI['audit'])
r = corri('path', entra(path=p))
vero(r and r['permissionDecision'] == 'deny' and 'nel file ' + p in r['permissionDecisionReason'], 'scriptPath: legge il file e nega', r)
# 9. guasti: entrata rotta, trascrizione assente, file assente, altro strumento, spento
vero(corri('rotta', '{non json') is None, 'entrata rotta: passa in silenzio')
vero(corri('senza-tr', entra(PROVA, tr='/non/esiste.jsonl')) is None, 'trascrizione assente e xhigh: passa')
vero(corri('senza-file', entra(path='/non/esiste.js')) is None, 'scriptPath che non c\'è: passa (lo dirà il Workflow)')
vero(corri('agent', entra(PROVA, tool='Agent')) is None, 'altro strumento: passa')
vero(corri('spento', entra(PROVA, cwd=os.path.join(LAB, 'spento'))) is None, 'progetto.json spento: passa')
vero(corri('sbilanciato', entra("export const meta={name:'x',description:'y'}\nagent('a', {label: 'x'")) is None,
     'copione che non si legge: passa')
# 10. metti: riscrive in linea, poi il copione gira in node con agent() finto
r = corri('metti', entra(PROVA, cwd=os.path.join(LAB, 'metti'), liv='max'))
vero(r and r['permissionDecision'] == 'allow' and '__kitAgent' in r['updatedInput']['script'] and r['updatedInput']['args'] == {'x': 1},
     'metti: allow + updatedInput, gli altri campi restano', r)
nuovo = r['updatedInput']['script']
vero(corri('metti-due-volte', entra(nuovo, cwd=os.path.join(LAB, 'metti'), liv='max')) is None, 'metti: un copione già riscritto passa')
js = os.path.join(LAB, 'gira.mjs')
open(os.path.join(LAB, 'riscritto.js'), 'w', encoding='utf-8').write(nuovo)
open(js, 'w').write(r"""
import fs from 'node:fs'
const src = fs.readFileSync(process.argv[2], 'utf8').replace(/^export const meta/m, 'const meta')
const AF = Object.getPrototypeOf(async function () {}).constructor
const visti = []
const agent = async (p, o) => { visti.push(o ?? null); return 'ok' }
const pipeline = async (items, ...st) => Promise.all(items.map(async (it, i) => { let v = it; for (const s of st) v = await s(v, it, i); return v }))
const f = new AF('agent', 'pipeline', 'parallel', 'phase', 'log', 'args', 'budget', 'workflow', src)
await f(agent, pipeline, async t => Promise.all(t.map(x => x())), () => {}, () => {}, undefined, {}, async () => null)
console.log(JSON.stringify(visti.map(o => [o?.label ?? o?.phase ?? null, o?.model ?? null, o?.effort ?? null, o?.agentType ?? null])))
""")
g = subprocess.run(['node', js, os.path.join(LAB, 'riscritto.js')], capture_output=True, text=True, timeout=60)
visti = json.loads(g.stdout or 'null')
atteso = [['senza', 'opus', 'high', None], ['pensatore', 'fable', 'max', None], ['cerca', None, 'high', 'cercatore'],
          ['gen', 'opus', 'high', 'general-purpose'], ['da-variabile', 'opus', 'high', None], ['A', 'opus', 'high', None],
          ['A', 'opus', 'high', None]]
vero(visti == atteso, 'metti: in node ogni agent() ha model/effort solo dove mancavano (anche da variabile e in pipeline)',
     {'visti': visti, 'err': g.stderr[-400:]})
# 11. metti sui copioni veri: il testo riscritto si legge ancora (sintassi)
for k, s in VERI.items():
    r = corri('metti-' + k, entra(s, cwd=os.path.join(LAB, 'metti'), liv='max'))
    f = os.path.join(LAB, 'vero-%s.js' % k)
    open(f, 'w', encoding='utf-8').write(r['updatedInput']['script'])
    c = subprocess.run(['node', '-e', "const fs=require('fs');const s=fs.readFileSync(process.argv[1],'utf8').replace(/^export const meta/m,'const meta');"
                        "new (Object.getPrototypeOf(async function(){}).constructor)('agent','pipeline','parallel','phase','log','args','budget','workflow',s);"
                        "console.log((s.match(/__kitAgent\\(/g)||[]).length)", f], capture_output=True, text=True, timeout=60)
    vero(c.returncode == 0 and int(c.stdout.strip() or 0) == s.count('agent(') + 1, 'metti sul copione vero %s: sintassi giusta, %s chiamate' % (k, c.stdout.strip()), c.stderr[-300:])
# 12. metti con scriptPath: resta nega
r = corri('metti-path', entra(path=p, cwd=os.path.join(LAB, 'metti')))
vero(r and r['permissionDecision'] == 'deny', 'metti con scriptPath: nega (il file non si riscrive)', r)
print('\n%d prove verdi' % ok)
