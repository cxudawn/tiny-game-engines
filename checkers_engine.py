# tiny-checkers-01 (MIT): bitboard checkers engine.
import json,os,random
import urllib.request as U
E=os.getenv("MAKEFUN_ENV_URL")
def post(p,b):
 return json.loads(U.urlopen(U.Request(E+p,data=json.dumps(b).encode())).read())
ST=[]
for s in range(32):
 r,f=s>>2,(s&3)*2+(s>>2&1)
 for a,b in((1,-1),(1,1),(-1,-1),(-1,1)):
  x,y=r+a,f+b;ST.append(x*4+y//2 if 0<=x<8 and 0<=y<8 else -1)
JP=[ST[ST[i]*4+i%4] if ST[i]>=0 else -1 for i in range(128)]
NM=["abcdefgh"[(s&3)*2+(s>>2&1)]+str(s//4+1) for s in range(32)]
AV=[0,0,2,4,7,11,16,0];PM=[];PK=[]
for s in range(32):
 r,f=s>>2,(s&3)*2+(s>>2&1);m=AV[r]-(f%7==0)+3*(2<=r<=5 and 2<=f<=5)
 if r==0:m+=(0,8,4,8)[s]
 PM.append(m);PK.append(3*(min(f,7-f)+min(r,7-r))-6)
R=random.Random(7);Z=[R.getrandbits(64) for _ in range(192)]
KV=175;MATE=100000;NB=5500
B=W=K=SD=QT=ND=AB=0;U0=[];TT={};KL=[0]*400
def bits(m):
 while m:b=m&-m;m^=b;yield b.bit_length()-1
def ad(out,pth,mv):out.append(("".join(NM[x] for x in pth),mv) if pth else mv)
def jmp(s0,s,kg,occ,them,tk,out,pth):
 d0,d1=(0,3) if kg else (0,1) if SD==0 else (2,3);any=0
 for d in range(d0,d1+1):
  l=JP[s*4+d]
  if l<0 or occ>>l&1:continue
  md=ST[s*4+d]
  if not them>>md&1:continue
  any=1;t=tk|1<<md;p2=pth+[l] if pth else None
  if not kg and (l>=28 if SD==0 else l<4):ad(out,p2,s0|l<<5|1<<10|t<<11)
  else:jmp(s0,l,kg,occ&~(1<<md),them&~(1<<md),t,out,p2)
 if not any and tk:ad(out,pth,s0|s<<5|tk<<11)
def gen(us,them,rt=0):
 occ=us|them;out=[];qui=[]
 for s in bits(us):
  jmp(s,s,K>>s&1,occ&~(1<<s),them,0,out,[s] if rt else None)
  kg=K>>s&1;d0,d1=(0,3) if kg else (0,1) if SD==0 else (2,3)
  for d in range(d0,d1+1):
   t=ST[s*4+d]
   if t>=0 and not occ>>t&1:
    v=s|t<<5|(not kg and (t>=28 if SD==0 else t<4))<<10;qui.append((NM[s]+NM[t],v) if rt else v)
 return out if out else qui
def ev():
 t=mt=n=0
 for mm,sg in((B,1),(W,-1)):
  for s in bits(mm):
   n+=1;j=s if sg>0 else 31-s;v=(KV,PK) if K>>s&1 else (100,PM);t+=sg*(v[0]+v[1][j]);mt+=sg*v[0]
 t+=int(mt*(24-n)/96)
 return t if SD==0 else -t
def mk(m):
 global B,W,K,SD,QT
 U0.append((B,W,K,QT));f,t=m&31,m>>5&31;cp=m>>11;kg=K>>f&1;bf=1<<f;bt=1<<t
 if SD:B,W=B&~cp,W&~bf|bt
 else:B,W=B&~bf|bt,W&~cp
 K&=~cp
 if kg:K=K&~bf|bt
 elif m>>10&1:K|=bt
 QT=0 if cp else QT+1;SD^=1
def um():
 global B,W,K,SD,QT
 B,W,K,QT=U0.pop();SD^=1
def sr(d,a,b,ply):
 global ND,AB
 ND+=1;AB|=ND>NB
 if AB or QT>=40:return 0
 ms=gen(B,W) if SD==0 else gen(W,B)
 if not ms:return -MATE+ply
 if d<=0 and not ms[0]>>11:return ev()
 h=Z[191] if SD else 0
 for mm,c0 in((B,0),(W,2)):
  for s in bits(mm):h^=Z[(c0+(K>>s&1))*32+s]
 h^=Z[128+QT];e=TT.get(h);tm=-1
 if e:
  tm=e[3]
  if e[0]>=d:
   s2=e[2]
   if e[1]==0 or e[1]==1 and s2>=b or e[1]==2 and s2<=a:return s2
   if e[1]==1:a=max(a,s2)
   else:b=min(b,s2)
   if a>=b:return s2
 def key(m):
  cp=m>>11
  if m==tm:return 1<<30
  if cp:return 1<<24|cp.bit_count()*16+(cp&K).bit_count()*32+(m>>10&1)
  return 1<<22 if m>>10&1 or m in(KL[ply*2],KL[ply*2+1]) else 0
 ms.sort(key=key,reverse=True);a0=a;bst=-MATE-1
 for m in ms:
  mk(m);s=-sr(d-1,-b,-a,ply+1);um()
  if AB:return 0
  if s>bst:bst=s;bm=m
  if s>a:a=s
  if a>=b:
   if not m>>11 and not m>>10&1:
    if KL[ply*2]!=m:KL[ply*2+1]=KL[ply*2];KL[ply*2]=m
   break
 TT[h]=(d,2 if bst<=a0 else 1 if bst>=b else 0,bst,bm)
 return bst
def choose(g):
 global B,W,K,SD,QT,ND,AB
 p=g["position"].split();B=W=K=0
 for i,c in enumerate(p[0]):
  if c!=".":
   if c in"bB":B|=1<<i
   else:W|=1<<i
   if c.isupper():K|=1<<i
 SD=p[1]!="b";QT=int(p[2])
 ms=gen(B,W,1) if SD==0 else gen(W,B,1)
 if len(ms)==1:return ms[0][0]
 TT.clear();best=ms[0]
 for d in range(1,41):
  ND=0;AB=0;alpha=-MATE-1;sc={}
  for txt,m in ms:
   mk(m);s=-sr(d-1,-MATE-1,-alpha,1);um()
   if AB:break
   sc[m]=s
   if s>alpha:alpha=s
  if AB:break
  ms.sort(key=lambda rm:sc[rm[1]],reverse=True);best=ms[0]
  if alpha>=MATE-128:break
 return best[0]
if __name__=="__main__":
 while 1:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":g=post("/move",{"game":g["game"],"move":choose(g)})
