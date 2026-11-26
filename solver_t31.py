import math,time
N=196883;P=time.perf_counter;R=sorted
def B(m):return(m&-m).bit_length()-1
def _nx(a,s):
 r=[a+1]if a<N else[]
 for b in s:
  if(v:=a*b)<=N:r.append(v)
  if b and(v:=a%b):r.append(v)
  v=1 if a==1 else(a**b if b<31 else 0)
  if 1<=v<=N:r.append(v)
  if 1<=(v:=a^b)<=N:r.append(v)
  if(v:=math.lcm(a,b))<=N:r.append(v)
 return r
def _mv(p,tk):return R({v for a in p for v in _nx(a,p)}-tk)
def _sc(c,dl):
 n=len(c)
 if n<3:return 0
 ix={v:i for i,v in enumerate(c)};a=[0]*n;rv=[0]*n
 for i,u in enumerate(c):
  m=0
  for v in _nx(u,c):
   if(j:=ix.get(v))is not None and j!=i:m|=1<<j;rv[j]|=1<<i
  a[i]=m
 act=(1<<n)-1
 while 1:
  rm=0;t=act
  while t:
   i=B(t);t&=t-1
   if not((a[i]&act)and(rv[i]&act)):rm|=1<<i
  if not rm:break
  act&=~rm
 if act.bit_count()<3:return 0
 def sm(m):
  s=0
  while m:s+=c[B(m)];m&=m-1
  return s
 am=act;best=0
 for s0 in R((i for i in range(n)if act&(1<<i)),key=c.__getitem__)[::-1]:
  if P()>dl or sm(am)<=best:break
  sb=1<<s0;ok=fr=sb
  while fr:
   nx=0;f=fr
   while f:nx|=rv[B(f)];f&=f-1
   nx&=am&~ok;ok|=nx;fr=nx
  ms=am&ok
  if ms.bit_count()<3:am&=~sb;continue
  def df(u,vs,ps,ln):
   nonlocal best
   if P()>dl:return
   o=a[u]&ms
   if ln>2 and(o&sb)and ps>best:best=ps
   cd=o&~vs
   if not cd or ps+sm(ms&~vs)<=best:return
   nx=[];cm=cd
   while cm:nx.append(B(cm));cm&=cm-1
   if len(nx)>1:nx.sort(key=c.__getitem__,reverse=1)
   for w in nx:df(w,vs|(1<<w),ps+c[w],ln+1)
  df(s0,sb,c[s0],1);am&=~sb
 return best
def _nb(s):
 hs=[x for x in s if x>=90000]
 return{h+1 for h in hs if h<N}|{h-1 for h in hs if h>1}|{v for h in hs for b in s if 90000<=(v:=h^b)<=N}
def _pr(s,lf,tk):
 mx=max(s);c=_sc(s,P()+.0005)if len(s)>2 and mx>=80000 else 0
 br=[x for x in s if x<33]
 if c:pr=c+lf*mx
 elif mx>=120000 and(br or any(u!=v and(u^v)<21 for u in s for v in s)):pr=(1+lf)*mx-(.4*mx if br and min(br)>lf else 0)
 else:pr=mx*(1+lf)*.45+max((v for a in s for v in _nx(a,s)if v not in tk),default=mx)*1.2
 return pr+12000*len({2,4,8,16}&set(s))
def _plan(my,tk,rem,dl):
 cp=_pr(my,rem,tk);bp=-1;bm=None;beam=[(my,None)]
 dm=min(4 if rem>12 else 3,rem-2);w=10 if dm>3 else 12
 for d in range(1,dm+1):
  nx=[];lf=rem-d;cnt={}
  for st,f0 in beam:
   if P()>dl:break
   mv=_mv(st,tk|set(st))
   for m in set(mv[-18:])|set([x for x in mv if x<41][:8]):
    ns=st+[m];fm=m if f0 is None else f0;pr=_pr(ns,lf,tk)
    if pr>bp:bp=pr;bm=fm
    nx.append((pr,ns,fm))
  nx.sort(reverse=1);beam=[]
  for _,ns,fm in nx:
   if cnt.get(fm,0)<2:cnt[fm]=cnt.get(fm,0)+1;beam.append((ns,fm))
   if len(beam)>=w:break
 return bm if bp>cp+60000 else None
def choose_move(turn,seat,owned):
 tk={x for v in owned.values()for x in v};my=owned[seat];mv=_mv(my,tk)
 if len(mv)<2:return mv[0]
 now=P();dl=now+.026;rem=(45-turn)//3+1;ms=set(mv)
 if rem>4 and max(my)<185000:
  if(cm:=_plan(my,tk,rem,now+.012))in ms:return cm
 cs=_sc(my,now+.003)
 if rem==1:return max(R(set(mv[-20:])|(_nb(my)&ms))[-24:],key=lambda m:(_sc(my+[m],P()+.0009),m))
 cand=(_nb(my)&ms)|set(mv[-12:])
 if min(my)>16:cand|={b for b in(1,2,4,8,16)if b in ms}
 ot={};on=set()
 for os in(1,2,3):
  if os==seat:continue
  om=set(_mv(owned[os],tk));on.update(om)
  if rem>1 and turn>15 and(om&ms):
   oos=_sc(owned[os],P()+.001)
   for c in om&ms&(_nb(owned[os])|set(R(om)[-5:])):
    if P()>dl-.012:break
    if(ns:=_sc(owned[os]+[c],P()+.0009))>oos+250000:ot[c]=max(ot.get(c,0),ns-oos)
 cand|=set(R(ot,key=ot.get,reverse=1)[:4])
 bv=-1e18;bm=mv[-1]
 for c in R(cand)[-16:][::-1]:
  if P()>dl:break
  s1=_sc(my+[c],P()+.001);g1=s1-cs
  v=g1*1.35+.45*ot.get(c,0)+.03*c-(60000 if c in on and not g1 else 0)-(15000 if c<101 else 0)
  if rem>1:
   cur=my+[c];ct=tk|{c}
   for _ in range(min(rem-1,3)):
    if P()>dl:break
    if not(m2:=_mv(cur,ct)):break
    k2=R((_nb(cur)&set(m2))|set(m2[-6:]))[-7:][::-1]
    pk=max(k2,key=lambda x:(_sc(cur+[x],P()+.0006)-(80000 if x in on else 0),x))
    cur=cur+[pk];ct.add(pk)
   v+=.85*(_sc(cur,P()+.0009)-cs)
  if v>bv:bv=v;bm=c
 return bm
