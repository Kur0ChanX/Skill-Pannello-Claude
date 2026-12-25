#!/usr/bin/env python3
"""Rifà archivio/C24/kit-in-chiaro.html (Mario 25/12 16:11 e 16:21: «se clicco mi deve far vedere i dettagli»).
Si cambiano solo i testi qui sotto. Uso: python3 -I archivio/C24/lavoro/kit-in-chiaro.py"""
import html
import os
import re
import sys

QUANDO = '25 dicembre 2026, ore 17:41'
CHAT = 'https://claude.ai/code/'
OK, META, FERMO = 'ok', 'meta', 'fermo'

# (titolo, una riga, (colore, stato), [(etichetta, testo)])
FA = [
 ('Non perde il lavoro', 'Salva una copia su GitHub mentre lavora.', (OK, 'Funziona'), [
  ('Come funziona', 'Dopo ogni pezzo finito Claude salva su GitHub. In più, durante il lavoro, un controllo mette da parte una copia di scorta senza che tu lo veda.'),
  ('Esempio', 'Oggi il computer di questa chat si è riavviato più volte: i file sono rimasti tutti.'),
  ('Limite', 'Un comando che sta girando in quel momento si perde e va rilanciato.')]),
 ('Non perde il filo', 'La chat piena si riassume da sola e continua.', (OK, 'Funziona'), [
  ('Come funziona', 'Quando la chat diventa troppo lunga, Claude ne fa un riassunto. Un programma gli rimette accanto le tue ultime parole esatte, le decisioni e il punto preciso del lavoro.'),
  ('Esempio', 'Questa chat si è riassunta 117 volte ed è sempre la stessa.'),
  ('Limite', 'Un dettaglio piccolo può sparire dal riassunto: Claude deve cercarlo, non inventarlo.')]),
 ('Non dice «fatto» senza prova', 'Se il codice non è provato, lo ferma.', (OK, 'Funziona'), [
  ('Come funziona', 'Se Claude cambia il codice e non lancia una prova, un controllo lo ferma prima che ti scriva «fatto».'),
  ('Esempio', 'In questo progetto era rimasto spento per sbaglio dalle 03:15 di stanotte. Trovato dal giro di prova e riacceso.'),
  ('Novità del 132', 'Riconosce anche il giro completo delle prove: prima a volte lo fermava a torto.')]),
 ('Blocca i comandi pericolosi', 'Niente cancellazioni in massa né storia riscritta.', (OK, 'Funziona'), [
  ('Come funziona', 'Una guardia legge ogni comando prima che parta. Quelli della lista vietata non partono, neanche nascosti dentro un comando più lungo.'),
  ('Esempio', 'Cancellare una cartella intera, riscrivere la storia su GitHub, spegnere programmi non suoi.'),
  ('Limite', 'Ferma quello che conosce. Per questo le cose rischiose te le chiede comunque.')]),
 ('Pubblica solo se è tutto verde', 'Prima le prove, poi l\'app si aggiorna.', (OK, 'Funziona'), [
  ('Come funziona', 'Prima di pubblicare parte un giro completo delle prove. Con una sola prova rossa non esce niente: si corregge e si rifà.'),
  ('Esempio', 'Il Kit 131 al primo giro aveva 7 prove rosse su 114. È uscito solo quando erano verdi tutte.')]),
 ('Segna le tue richieste', 'Ogni tuo messaggio ha un esito scritto.', (META, 'Da migliorare'), [
  ('Come funziona', 'Ogni richiesta finisce in un registro: fatta, a metà, in coda o in attesa di te. «Fatta» vale solo con una prova.'),
  ('Cosa manca', 'Alcune righe dicono «aspetta te» ma credo siano già risolte: le sto ricontrollando.'),
  ('Come la usi', 'Scrivi «aperte» in una chat e ti dà l\'elenco di quel progetto.')]),
 ('Ti fa domande con le scelte', 'Numerate, col consiglio.', (OK, 'Migliorato col 132'), [
  ('Come funziona', 'Ogni domanda ha un codice, una spiegazione, le scelte numerate e il mio consiglio. Rispondi con un numero.'),
  ('Novità del 132', 'La domanda è intera una volta al giorno, poi diventa una riga. Prima tornava intera a ogni messaggio.'),
  ('Da vedere', 'È provato con le prove automatiche. Nelle chat vere lo vedrai da oggi.')]),
 ('Tiene d\'occhio i consumi', 'Avvisa se una chat spreca token.', (OK, 'Migliorato col 132'), [
  ('Cosa sono i token', 'I pezzetti di testo che Claude legge e scrive. Consumano il tuo limite della settimana.'),
  ('Come funziona', 'Un controllo conta quanto spende ogni chat e avvisa quando è molto più del solito.'),
  ('Novità del 132', 'Ogni lunedì confronta la settimana con quella prima: quanto pesa ripartire dopo un riassunto, quali strumenti non si usano mai, dove va la spesa.'),
  ('Da vedere', 'Il primo confronto vero arriva quando ci sono due settimane misurate.')]),
 ('Prova se stesso', 'Una chat finta vive una giornata intera.', (META, 'A metà'), [
  ('Come funziona', 'In una copia del progetto una chat finta riceve messaggi, fa domande, si riassume e pubblica. Si guarda cosa si rompe.'),
  ('Esempio', 'Oggi ha provato anche Capodanno e il cambio dell\'ora: 449 prove verdi e 2 rosse, corrette.'),
  ('Cosa manca', 'Parte solo quando la lancio io. Deve partire da sola di notte sul tuo PC.')]),
 ('Si aggiorna da solo', 'Il kit nuovo arriva senza che tu faccia niente.', (META, 'A metà'), [
  ('Come funziona', 'Ogni progetto controlla se c\'è un kit nuovo, lo installa e lancia le prove. Se una è rossa torna a quello di prima.'),
  ('Quando ti chiede', 'Solo per i file più delicati, per esempio la guardia: lì serve il tuo sì.'),
  ('Cosa manca', 'Diversi progetti sono indietro: li trovi più sotto.')]),
]
TE = [
 ('Rispondi a Parigi in tasca', 'Aspetta un numero: 1, 2 o 3.', None, [
  ('A cosa serve', 'È ferma al Kit 76: senza risposta non prende nessuna delle correzioni nuove.'),
  ('Come si fa', f'Apri [la chat di Parigi in tasca]({CHAT}session_01WTjqUuQ1QSLtauWfhATxLe) e rispondi alla domanda in fondo.')]),
 ('Sblocca EdilCannas', 'È ferma su un permesso da approvare.', None, [
  ('A cosa serve', 'Sta controllando il kit scaricato e aspetta il permesso di lanciare un comando. Finché non rispondi resta ferma.'),
  ('Come si fa', f'Apri [la chat di EdilCannas]({CHAT}session_01WTjqUtH2BKCcFUjVEamSaA), leggi il comando nel riquadro e scegli se approvarlo. Se non ti convince, mandami la foto.')]),
 ('Dai il sì in RVC e in Jona', 'Il kit chiede l\'ok per i file delicati.', None, [
  ('A cosa serve', 'Finisce di installare il kit nel progetto. In RVC riguarda la guardia che blocca i comandi pericolosi.'),
  ('Come si fa', f'Apri [RVC Main]({CHAT}session_01WTjqUugijeHTF361XcZ6rG) e rispondi alla B487. Poi apri [Jona Main]({CHAT}session_01WTjqUu6yDpB9YoZBkWUzez) e rispondi alla B66.')]),
 ('Togli la chiave vecchia da Disneyland', 'Blocca l\'arrivo del kit nuovo.', None, [
  ('A cosa serve', 'La chiave vecchia manda il progetto a cercare il kit con un accesso che non va più bene.'),
  ('Come si fa', f'Apri [la chat di Disneyland]({CHAT}session_01WTjqUtN2ZoLeC6itKWoqCh): i passi sono nella sua domanda B73. Quando hai finito scrivi «fatto» lì.')]),
 ('Chiudi la regola su GitHub', 'Protegge il ramo principale del kit.', None, [
  ('A cosa serve', 'Il 24 dicembre un\'altra chat ha scritto per sbaglio sul ramo principale. Con la regola non può più succedere.'),
  ('Come si fa', 'I passi te li ho dati stanotte alle 01:19. Se l\'hai già messa scrivimi «fatto» e la controllo io. La pagina è [Rules su GitHub](https://github.com/Kur0ChanX/Skill-Pannello-Claude/settings/rules).')]),
 ('Manda le ultime prove in RVC', 'Ne restano due principali.', None, [
  ('A cosa serve', 'Si vede se il kit regge nel lavoro vero, non solo nelle prove automatiche.'),
  ('Come si fa', 'Scrivimi «prove» nella chat Casa del Kit e ti ridò i due messaggi pronti da copiare.')]),
]
ME = [
 ('Vedere il Kit 132 dal vivo', 'È uscito: ora si guarda se regge nelle chat vere.', (META, 'In corso'), [
  ('Cosa faccio', 'Guardo i messaggi di questa chat e i conti della settimana. Se qualcosa non va lo correggo e te lo dico.')]),
 ('Risentire SPA', 'Non ha risposto sul kit nuovo.', (META, 'In corso'), [
  ('Cosa faccio', 'Le ho riscritto io con l\'avviso del 132. Ti dico solo il risultato.')]),
 ('Pulire l\'elenco delle richieste', 'Via le righe già risolte.', (META, 'Da fare'), [
  ('Cosa faccio', 'Controllo una per una le righe «aspetta te» e chiudo quelle che hanno già la prova.')]),
 ('Giro di notte sul tuo PC', 'Le prove del kit partono da sole.', (FERMO, 'Dopo'), [
  ('Cosa serve prima', 'Il progetto del kit va reso privato. Oggi è pubblico e non è sicuro collegarci il tuo PC.'),
  ('Cosa faccio', 'Ti preparo i passi per renderlo privato.')]),
]
DOVE = [
 ('Pronti in Tavola', 'Kit 130', (OK, 'A posto'), [('Situazione', 'Ha installato il Kit 130 stamattina. Il 132 deve arrivare da solo.')]),
 ('Stato Avanzamento', 'Kit 130', (OK, 'A posto'), [('Situazione', 'Ha installato il Kit 130 stamattina. Il 132 deve arrivare da solo.')]),
 ('RVC', 'Kit 129', (META, 'Aspetta il tuo sì'), [('Cosa aspetta', f'La risposta alla B487, in [RVC Main]({CHAT}session_01WTjqUugijeHTF361XcZ6rG).')]),
 ('Jona', 'Kit 129', (META, 'Aspetta il tuo sì'), [('Cosa aspetta', f'La risposta alla B66, in [Jona Main]({CHAT}session_01WTjqUu6yDpB9YoZBkWUzez).')]),
 ('EdilCannas', 'Kit 129', (META, 'Aspetta un permesso'), [('Cosa aspetta', f'Un permesso da approvare, in [questa chat]({CHAT}session_01WTjqUtH2BKCcFUjVEamSaA).')]),
 ('Disneyland', 'Kit 76', (META, 'Chiave da togliere'), [('Cosa aspetta', f'La chiave vecchia tolta: i passi sono in [questa chat]({CHAT}session_01WTjqUtN2ZoLeC6itKWoqCh).')]),
 ('Parigi in tasca', 'Kit 76', (META, 'Aspetta il tuo sì'), [('Cosa aspetta', f'Un numero, 1, 2 o 3, in [questa chat]({CHAT}session_01WTjqUuQ1QSLtauWfhATxLe).')]),
 ('SPA', 'Non si sa', (FERMO, 'Non risponde'), [('Situazione', 'Stamattina non ha risposto. Le ho riscritto io con l\'avviso del 132.')]),
 ('BDS', 'Non si sa', (FERMO, 'Chat non trovata'), [('Situazione', 'La chat che conoscevo non c\'è più. Il kit si controlla da solo quando ne apri una nuova.')]),
]
KIT = [
 ('A', 'Messaggi senza doppioni', 'Le domande vecchie non riempiono più la chat.', [
  ('Prima', 'La stessa domanda di 10 righe tornava intera in ogni messaggio, con l\'elenco «Aspettano te» uguale.'),
  ('Dopo', 'Intera una volta al giorno, poi una riga col numero e le scelte. Un elenco uguale non si ripete.')]),
 ('B', 'Puoi scrivere mentre lavoro', 'Il tuo messaggio va in coda.', [
  ('Prima', 'Troppe regole su cosa fare se scrivi a metà lavoro: a volte Claude si interrompeva.'),
  ('Dopo', 'Una regola sola: finisce il pezzo che ha in mano, poi fa quello che hai scritto.')]),
 ('C', 'Domande più chiare da vedere', 'Divise bene, con le parole importanti in grassetto.', [
  ('Prima', 'Un paragrafo lungo, tutto uguale.'),
  ('Dopo', 'Una idea per riga e le parole chiave in grassetto.')]),
 ('D', 'Regole che non si contraddicono', 'Corrette le ultime sei.', [
  ('Prima', 'Due regole dicevano cose opposte, e Claude ne seguiva una a caso.'),
  ('Dopo', 'Per esempio: una chat lasciata da sola ti propone le funzioni nuove, non le fa. Cambiano anche due regole bloccate: gli avvisi all\'avvio e il titolo giallo.')]),
 ('E', 'Consumi sotto controllo', 'Ogni lunedì sai se salgono o scendono.', [
  ('Prima', 'Si vedeva solo il giorno in cui una chat spendeva troppo.'),
  ('Dopo', 'Il confronto con la settimana prima. Per ora è una pagella: ti dice i numeri, non risparmia da sola.'),
  ('Strumenti tolti', 'Tre di quelli mai usati. Gli altri restano, perché alcune procedure del kit li chiamano.')]),
 ('F', 'Quiz di memoria solo quando serve', 'Non più ogni giorno.', [
  ('Cos\'è', 'Poche domande a Claude dopo un riassunto, per vedere se ricorda bene.'),
  ('Dopo', 'Si rifà solo quando cambia il programma che passa la memoria.')]),
 ('G', 'Meno falsi allarmi', 'Spenti gli avvisi che non servono.', [
  ('Prima', 'Avvisava per errori che stavano già sparendo, e dava per fermi giri di GitHub già finiti.'),
  ('Dopo', 'Se l\'errore è in calo tace. Prima di dire «fermo» controlla due volte.')]),
]


def testo(t):
    t = html.escape(t, quote=False)
    return re.sub(r'\[([^\]]+)\]\((https://[^)]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)


def voce(titolo, riga, stato, dettagli, segno=''):
    s = f'<span class="stato {stato[0]}">{testo(stato[1])}</span>' if stato else ''
    b = f'<b class="segno">{segno}</b>' if segno else ''
    d = ''.join(f'<dt>{testo(e)}</dt><dd>{testo(x)}</dd>' for e, x in dettagli)
    return (f'<li><details><summary>{b}<span class="testa"><strong>{testo(titolo)}</strong><span class="riga">{testo(riga)}</span>{s}</span>'
            f'<i class="freccia" aria-hidden="true"></i></summary><dl>{d}</dl></details></li>')


def parte(titolo, sotto, voci, classe=''):
    return f'<section{f" class={classe}" if classe else ""}><h2>{testo(titolo)}</h2><p class="sotto">{testo(sotto)}</p><ul>{"".join(voci)}</ul></section>'


STILE = '''
:root{--fondo:#e9eef2;--foglio:#f8fafb;--testo:#14232e;--tenue:#4c606e;--riga:#cbd6de;--blu:#0f5c8c;--blu-chiaro:#dbe9f2;--ok:#1c7a4b;--meta:#975400;--fermo:#5f6f7b;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--fondo:#0f1920;--foglio:#17242d;--testo:#e6eef3;--tenue:#a3b5c1;--riga:#2c3e4a;--blu:#7cc0e8;--blu-chiaro:#1d3645;--ok:#5fcb93;--meta:#f0ad4e;--fermo:#9fb0bc;color-scheme:dark}}
*{box-sizing:border-box}
body{margin:0;background:var(--fondo);color:var(--testo);font:17px/1.5 "Avenir Next",Avenir,"Segoe UI Variable Text","Segoe UI",Roboto,sans-serif;padding-bottom:56px}
.pagina{max-width:760px;margin:0 auto;padding:0 16px}
header{padding:36px 4px 24px}
h1{font-size:clamp(34px,8vw,50px);line-height:1.05;letter-spacing:-.02em;margin:0 0 14px;text-wrap:balance}
h2{font-size:25px;line-height:1.2;letter-spacing:-.01em;margin:0 0 6px;text-wrap:balance}
p{margin:0}header p{font-size:19px}
header .data,.sotto{color:var(--tenue)}header .data{font-size:15px;margin-top:12px}
button{margin-top:18px;font:inherit;font-weight:600;color:var(--blu);background:none;border:1.5px solid var(--blu);border-radius:999px;padding:9px 18px;min-height:44px;cursor:pointer}
section{background:var(--foglio);border-radius:14px;padding:24px 20px 10px;margin-bottom:16px}
section.prima{background:var(--blu-chiaro)}
.sotto{margin-bottom:14px}
ul{list-style:none;margin:0;padding:0}li{border-top:1px solid var(--riga)}
summary{display:flex;align-items:flex-start;gap:12px;padding:14px 0;cursor:pointer;list-style:none}
summary::-webkit-details-marker{display:none}
.testa{flex:1;min-width:0;display:block}.testa strong{display:block;font-size:18px;line-height:1.3}
.riga{display:block;color:var(--tenue)}
.segno{width:22px;flex:none;font-size:20px;line-height:1.2;color:var(--blu)}
.stato{display:inline-flex;align-items:center;gap:7px;font-size:14px;font-weight:600;margin-top:5px}
.stato::before{content:"";width:10px;height:10px;border-radius:50%;background:currentColor;flex:none}
.ok{color:var(--ok)}.meta{color:var(--meta)}.fermo{color:var(--fermo)}
.freccia{flex:none;width:10px;height:10px;margin:7px 4px 0 0;border-right:2.5px solid var(--blu);border-bottom:2.5px solid var(--blu);transform:rotate(45deg);transition:transform .18s}
details[open] .freccia{transform:translateY(5px) rotate(225deg)}
dl{margin:0 0 18px;padding:2px 0 2px 14px;border-left:3px solid var(--blu)}
dt{font-size:14px;font-weight:700;color:var(--blu)}dd{margin:0 0 12px;max-width:62ch}dd:last-child{margin-bottom:0}
a{color:var(--blu);font-weight:600;text-underline-offset:3px}
summary:focus-visible,a:focus-visible,button:focus-visible{outline:3px solid var(--blu);outline-offset:3px;border-radius:6px}
@media (min-width:700px){section{padding:30px 32px 14px}}
@media (prefers-reduced-motion:reduce){.freccia{transition:none}}
'''
JS = '''const b=document.querySelector("button"),d=[...document.querySelectorAll("details")];
const nome=()=>{b.textContent=d.every(x=>x.open)?"Chiudi tutto":"Apri tutto"};
b.onclick=()=>{const apri=!d.every(x=>x.open);d.forEach(x=>x.open=apri);nome()};d.forEach(x=>x.addEventListener("toggle",nome));'''


def pagina():
    corpo = [
        '<header><h1>Il kit in chiaro</h1><p>Il kit è l\'insieme di regole e controlli che fa lavorare Claude allo stesso modo in tutti i tuoi progetti. '
        'Tocca una riga per vedere i dettagli.</p>'
        f'<p class="data">Situazione del {QUANDO}. Ultima versione uscita: Kit 132.</p><button type="button">Apri tutto</button></header>',
        parte('Cosa manca: tocca a te', 'In ordine: le prime due sono chat ferme che aspettano solo te.', [voce(*v, segno=str(n)) for n, v in enumerate(TE, 1)], 'prima'),
        parte('Cosa manca: tocca a me', 'Vado avanti senza aspettarti.', [voce(*v) for v in ME]),
        parte('Cosa porta il Kit 132', 'I sette pezzi a cui hai detto sì, usciti oggi.', [voce(t, r, (OK, 'Uscito'), d, n) for n, t, r, d in KIT]),
        parte('Cosa fa oggi', 'Sette cose funzionano bene, tre vanno migliorate.', [voce(*v) for v in FA]),
        parte('Dove è installato', 'Come l\'hanno detto le altre chat.', [voce(*v) for v in DOVE]),
        parte('Fermo perché l\'hai deciso tu', 'Riparte quando scrivi «riprendi».', [voce('Kit leggero', 'Togliere quello che Claude sa già fare da solo.', (FERMO, 'Fermo'), [
            ('A cosa serve', 'Meno regole da leggere: ogni chat parte più leggera e più lucida.'), ('A che punto', 'Tre pezzi fatti, tre da fare.')])]),
    ]
    return ('<!doctype html>\n<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Il kit in chiaro</title>'
            f'<style>{STILE}</style></head>\n<body><div class="pagina">\n' + '\n'.join(corpo) + f'\n</div><script>{JS}</script></body></html>\n')


if __name__ == '__main__':
    fuori = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'kit-in-chiaro.html')
    with open(fuori, 'w', encoding='utf-8') as f:
        f.write(pagina())
    print(fuori, file=sys.stderr)
