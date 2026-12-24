import sys,subprocess,time
ps=[subprocess.Popen([sys.executable,'-c',f'import time\nt=time.time()\nwhile time.time()-t<{sys.argv[1]}: pass']) for _ in range(4)]
[p.wait() for p in ps]
