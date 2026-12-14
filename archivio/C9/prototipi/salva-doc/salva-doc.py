#!/usr/bin/env python3
"""PROTOTIPO (solo per la prova del giudice 24): salva da solo i documenti di testo sotto docs/ e archivio/."""
import fcntl, json, os, subprocess, sys, time
ZONE = ('docs/', 'archivio/'); FUORI = ('docs/kit-progetto/',)
TESTO = ('.md', '.txt', '.json', '.csv', '.jsonl')
def git(c, *a, t=15):
    r = subprocess.run(['git', '-c', 'core.quotepath=off', *a], cwd=c, capture_output=True, text=True, timeout=t)
    return r.returncode, r.stdout, r.stderr
def salva(c, ritenta=3):
    gd = git(c, 'rev-parse', '--git-dir')[1].strip(); gd = gd if os.path.isabs(gd) else os.path.join(c, gd)
    ramo = git(c, 'branch', '--show-current')[1].strip()
    if not ramo or any(os.path.exists(os.path.join(gd, f)) for f in ('MERGE_HEAD', 'rebase-merge', 'rebase-apply', 'CHERRY_PICK_HEAD')):
        return 'salto: merge a metà o senza ramo'
    with open(os.path.join(gd, 'salva-doc.lock'), 'w') as lk:
        try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: return 'salto: un altro salvataggio in corso'
        rc, out, _ = git(c, 'status', '--porcelain', '-z', '--untracked-files=all', '--', *ZONE)
        files = []
        for v in out.split('\0'):
            if len(v) < 4 or v[:2] in ('UU', 'AA', 'DD') or v[0] == 'R': continue
            f = v[3:]
            if f.startswith(ZONE) and not f.startswith(FUORI) and f.lower().endswith(TESTO): files.append(f)
        if not files: return 'niente'
        for giro in range(ritenta):
            a = git(c, 'add', '--', *files)
            k = git(c, 'commit', '-q', '--only', '-m', 'Documenti salvati da soli: ' + ', '.join(os.path.basename(f) for f in files[:4]), '--', *files) if a[0] == 0 else a
            if k[0] == 0: break
            if 'index.lock' not in (a[2] + k[2]): return 'commit fallito: ' + (a[2] + k[2]).strip()[:120]
            time.sleep(0.15)
        else: return 'commit fallito: indice occupato'
        p = git(c, 'push', '-q', 'origin', f'HEAD:refs/heads/{ramo}', t=10)
        esito = 'salvato e mandato' if p[0] == 0 else ('push rifiutato (un altro ha scritto)' if 'rejected' in p[2] or 'fetch first' in p[2] else 'push fallito')
        json.dump({'esito': esito, 'file': files, 'ora': time.time()}, open(os.path.join(gd, 'salva-doc.json'), 'w'))
        return esito + ' · ' + str(len(files)) + ' file'
if __name__ == '__main__':
    print(salva(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3))
