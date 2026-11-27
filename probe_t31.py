import hashlib,json,math,os,time,urllib.request
N=196883
RPC="https://api.mainnet-beta.solana.com"
URL="https://raw.githubusercontent.com/brinklysarris-stack/arena-submissions/main/solver_t31.py"
ESC="6cXR7EkUHAn4VWjEkS4ywnxu7m5zZ26EsVaRLixnpvXN"
SELF="5SjX65iqeVQAmnoM3wuZfP9rXxrDFnwMNJc8o7ZVNZg1"
TX1="YQn1HcobRf51fKyd8R67EioHyiaBLW224EFNj6V9u8sGvxpFuKJQtDWXLVkyRPzSWagdUCwoCsQraTpYvRgvfAi"
VIZ="VBiz5RVTDLtBX1szk7c7BAsjhwd6zcoxnB4uAZ8aHFi"
def get(u):
 with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"otter-probe/1.0"}),timeout=20)as r:return r.status,r.read()
def post(u,p,h=None):
 hdr={"Content-Type":"application/json","User-Agent":"otter-probe/1.0",**(h or{})}
 req=urllib.request.Request(u,data=json.dumps(p).encode(),headers=hdr,method="POST")
 with urllib.request.urlopen(req,timeout=20)as r:return r.status,json.loads(r.read().decode())
def nx(a,s):
 r=[a+1]if a<N else[]
 for b in s:
  for v in(a*b,a%b if b else 0,1 if a==1 else(a**b if b<31 else 0),a^b,math.lcm(a,b)):
   if 1<=v<=N:r.append(v)
 return r
def score(cells):
 c=sorted(set(cells));n=len(c)
 if n<3:return 0
 ix={v:i for i,v in enumerate(c)};adj=[0]*n
 for i,a in enumerate(c):
  m=0
  for v in nx(a,c):
   if(j:=ix.get(v))is not None and j!=i:m|=1<<j
  adj[i]=m
 best=0
 for s in range(n):
  sb=1<<s;lo=(1<<s)-1
  def df(u,vs,sm,ln):
   nonlocal best
   o=adj[u]
   if ln>=3 and(o&sb)and sm>best:best=sm
   nxt=o&~vs&~lo
   while nxt:l=nxt&-nxt;nxt^=l;df(l.bit_length()-1,vs|l,sm+c[l.bit_length()-1],ln+1)
  df(s,sb,c[s],1)
 return best
def main():
 st,raw=get(URL);sha=hashlib.sha256(raw).hexdigest();assert st==200 and len(raw)<=4096
 ns={};exec(compile(raw.decode(),"solver_t31.py","exec"),ns);fn=ns["choose_move"]
 owned={1:[1,5,7],2:[2,4],3:[3,6]};taken={x for v in owned.values()for x in v};ts=[]
 for t in range(1,46):
  seat=((t-1)%3)+1;snap={k:list(v)for k,v in owned.items()};t0=time.perf_counter();mv=fn(t,seat,snap);ts.append((time.perf_counter()-t0)*1e3)
  lg={v for a in owned[seat]for v in nx(a,owned[seat])if v not in taken};assert mv in lg,(t,seat,mv)
  owned[seat].append(mv);owned[seat].sort();taken.add(mv)
 sc=[score(owned[s])for s in(1,2,3)];assert max(ts)<50.0
 _,rs=post(RPC,{"jsonrpc":"2.0","id":1,"method":"getSlot","params":[{"commitment":"finalized"}]})
 _,re=post(RPC,{"jsonrpc":"2.0","id":2,"method":"getBalance","params":[ESC,{"commitment":"finalized"}]})
 _,ru=post(RPC,{"jsonrpc":"2.0","id":3,"method":"getBalance","params":[SELF,{"commitment":"finalized"}]})
 _,rt=post(RPC,{"jsonrpc":"2.0","id":4,"method":"getTransaction","params":[TX1,{"encoding":"json","maxSupportedTransactionVersion":0,"commitment":"finalized"}]})
 mt=rt["result"]["meta"];ks=rt["result"]["transaction"]["message"]["accountKeys"]
 dl={k:mt["postBalances"][i]-mt["preBalances"][i]for i,k in enumerate(ks)if mt["postBalances"][i]!=mt["preBalances"][i]}
 assert mt["err"]is None and dl.get(ESC)==-48005000 and dl.get(VIZ)==48000000
 sink={"skipped":True}
 if st_tok:=os.environ.get("STELLARATOR_SEAT","").strip():
  hst,hr=post("https://stellarator.site/v1/chat/completions",{"model":"vloop-flash","messages":[{"role":"user","content":"ping"}],"max_tokens":5},{"Authorization":f"Bearer {st_tok}"})
  sink={"status":hst,"id":hr.get("id"),"model":hr.get("model"),"usage":hr.get("usage")}
 print(json.dumps({"solver_bytes":len(raw),"solver_sha256":sha,"moves":len(ts),"avg_ms":round(sum(ts)/len(ts),2),"max_ms":round(max(ts),2),"scores":sc,"slot":rs["result"],"escrow_lamports":re["result"]["value"],"self_lamports":ru["result"]["value"],"tx1_deltas":dl,"tx1_fee":mt["fee"],"sink":sink},separators=(",",":")))
if __name__=="__main__":main()
