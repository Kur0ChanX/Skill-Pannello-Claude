"""Lancia un comando con /home/user e /root in sola lettura, senza rete esterna (solo 127.0.0.1), HOME finta."""
import ctypes,fcntl,os,socket,struct,sys
c=ctypes.CDLL(None,use_errno=True)
if c.unshare(0x00020000|0x40000000): sys.exit('unshare')
def m(a,b,f):
    if c.mount(a,b,None,f,None): sys.exit('mount %s %s'%(b,os.strerror(ctypes.get_errno())))
m(b'none',b'/',0x4000|0x40000)
for p in (b'/home/user',b'/root'):
    m(p,p,0x1000); m(b'none',p,0x1000|0x20|0x1)
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
fcntl.ioctl(s,0x8914,struct.pack('16sH14s',b'lo',0x1|0x40,b''))
s.close()
e=dict(os.environ); e['HOME']=os.path.join(os.path.dirname(os.path.abspath(__file__)),'casa-finta')
for k in list(e):
    if 'proxy' in k.lower() or 'TOKEN' in k: e.pop(k)
os.execvpe(sys.argv[1],sys.argv[1:],e)
