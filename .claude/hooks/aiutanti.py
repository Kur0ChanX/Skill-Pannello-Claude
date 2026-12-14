#!/usr/bin/env python3
"""Aiutanti col motore scelto (14/12, C8; Mario: «valutare bene anche sonnet e pensiero basso … solo pro»).

La regola c'era (skill chat-parallela «Aiutanti»: aiutante dedicato col motore leggero, mai `general-purpose`), ma
mancavano gli aiutanti dedicati: misura 12-14/12, 22 aiutanti su 22 generici, 15 col motore della chat (Fable, il più
caro): circa un terzo della spesa. Ora ci sono `.claude/agents/cercatore.md` (Sonnet) e `analista.md` (Opus).

PreToolUse su `Agent`: tipo generico (`general-purpose`, `claude` o nessuno) SENZA `model` → nega e dice cosa usare.
Passano: ogni altro tipo (`cercatore`, `analista`, `fork`, `Explore`…) e un `model` scritto apposta (anche `fable`,
skill fable-opus). Il pensiero della chat principale non cambia: cambia solo chi fa il lavoro meccanico.
Un guasto dell'hook lascia passare (non ferma il lavoro). Prova: python3 -I tools/test-aiutanti.py
"""
import json
import sys

GENERICI = {'', 'general-purpose', 'claude'}
MOTIVO = ('Aiutante generico senza motore scelto: prenderebbe quello della chat (12-14/12: 15 aiutanti su 22 con Fable, '
          'un terzo della spesa). Usa `cercatore` (Sonnet: cercare, leggere, misurare, raccogliere dati, far girare '
          'prove) o `analista` (Opus: rapporti con giudizio, revisioni, verifiche); per un lavoro che chiede un motore '
          'preciso scrivi `model` (Fable solo col piano della skill fable-opus). Se nell\'elenco non ci sono, scrivi '
          '`model`.')


def main():
    try:
        d = json.load(sys.stdin)
    except Exception:
        return 0
    if d.get('tool_name') != 'Agent':
        return 0
    i = d.get('tool_input') or {}
    if str(i.get('subagent_type') or '').strip() not in GENERICI or str(i.get('model') or '').strip():
        return 0
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                             'permissionDecisionReason': MOTIVO}}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)
