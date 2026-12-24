// Solo per la prova: accende il pannello vero (register.tsx, non toccato) e in più un comando che chiama `destinatario` col suo `$`.
import type { Register } from 'claude-code'
import { destinatario, register as vero } from './register'
export const register: Register = (on, opzioni) => {
  vero(on, opzioni)
  on('command.run', { command: 'prova-destinatario' }, async ($, e) => {
    const { a, ultima } = JSON.parse(e.args)
    return { text: JSON.stringify(await destinatario($, Object.freeze(a), ultima)) }
  })
}
