import json,re,subprocess,sys,time,urllib.request,urllib.error,concurrent.futures as cf
from urllib.parse import urlsplit
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36"
def get(url,ua=UA,ref=None,n=65536,t=10):
    h={"User-Agent":ua}
    if ref:h["Referer"]=ref
    s=time.time()
    try:
        r=urllib.request.urlopen(urllib.request.Request(url,headers=h),timeout=t)
        d=r.read(n); return r.status,r.headers.get("Content-Type"),len(d),d,r.geturl(),round(time.time()-s,1)
    except urllib.error.HTTPError as e: return e.code,str(e.headers.get("Server")),0,b"",url,round(time.time()-s,1)
    except Exception as e: return type(e).__name__,str(e)[:70],0,b"",url,round(time.time()-s,1)
def show(*a): print("|".join(str(x) for x in a),flush=True)
L=[l.strip() for l in open("playlist.m3u",encoding="utf-8")]
items=[];name=ua=None
for l in L:
    if l.startswith("#EXTINF"): name=l.split(",")[-1].strip();ua=None
    elif l.startswith("#EXTVLCOPT:http-user-agent="): ua=l.split("=",1)[1]
    elif l.startswith("http"): items.append((name,l.split("|")[0],ua,"https://www.seirsanduk.online/" if "|Ref" in l else None))
print("## header variants (exoplayer UA / listed UA / browser UA)")
seen={}
for n,u,ua,ref in items:
    h=urlsplit(u).netloc
    if seen.get(h,0)>=2: continue
    seen[h]=seen.get(h,0)+1
    out=[]
    for k,a in (("exo","ExoPlayerLib/2.19.1"),("listed",ua or UA),("chrome",UA)):
        r=get(u,a,ref);out.append(f"{k}:{r[0]},{r[1]},{r[2]}b,{r[5]}s");time.sleep(1)
    show(n,u[:90],*out)
print("## ffprobe + 12s sustained read, one at a time per host")
def probe(it):
    n,u,ua,ref=it
    b=["-user_agent",ua or UA]+(["-headers",f"Referer: {ref}\r\n"] if ref else [])
    try:
        p=subprocess.run(["ffprobe","-v","error","-rw_timeout","12000000",*b,"-show_entries","stream=codec_name,width,height,field_order","-of","csv=p=0",u],capture_output=True,text=True,timeout=40)
        c=" ".join(sorted(set(p.stdout.split())));e=p.stderr.strip().splitlines()[:1]
        if not c:return n,u,"FAIL",e
        s=time.time()
        q=subprocess.run(["ffmpeg","-v","error","-rw_timeout","12000000",*b,"-i",u,"-t","12","-c","copy","-f","null","-progress","-","-"],capture_output=True,text=True,timeout=50)
        t=re.findall(r"out_time=(\S+)",q.stdout)
        return n,u,c,"played",t[-1] if t else None,"wall",round(time.time()-s,1),q.stderr.strip().splitlines()[:1]
    except subprocess.TimeoutExpired: return n,u,"TIMEOUT"
g={}
for i in items:g.setdefault(urlsplit(i[1]).netloc,[]).append(i)
def host(v): 
    for i in v: show(*[str(x)[:130] for x in probe(i)])
with cf.ThreadPoolExecutor(12) as ex: list(ex.map(host,g.values()))
print("## concurrency on relay (1,3,6 parallel)")
R=[i for i in items if "213.91.179.28" in i[1]]
for k in (1,3,6):
    with cf.ThreadPoolExecutor(k) as ex:
        show(k,[(r[0],r[2],r[5]) for r in ex.map(lambda i:get(i[1],i[2] or UA,n=500000,t=12),R[:k])])
    time.sleep(5)
print("## official sites: any published HLS / player embeds")
for s in ["https://bnt.bg/live","https://tv.bnt.bg/bnt1","https://tv.bnt.bg/bnt2","https://tv.bnt.bg/bnt3","https://tv.bnt.bg/bnt4","https://btvplus.bg/live/","https://nova.bg/live","https://www.bgonair.bg/live","https://www.bgonair.bg/tvonline","https://euronewsbulgaria.com/live","https://www.bloombergtv.bg/live","https://www.bloombergtv.bg/video","https://skat.bg/live","https://www.skat.bg/","https://www.armymedia.bg/","https://sedemosmi.tv/","https://sedemosmi.tv/live/","https://eurocom.bg/live","https://eurocom.bg/","https://planeta.tv/","https://www.city.bg/","https://thevoice.bg/","https://tv1.bg/","https://live.ecomservice.bg/hls/stream.m3u8"]:
    r=get(s,n=900000);t=r[3].decode("utf8","ignore").replace("\\/","/")
    m=set(re.findall(r'[^"\'\s<>]+\.m3u8[^"\'\s<>]*',t));f=set(re.findall(r'<iframe[^>]+src=["\']([^"\']+)',t))
    lv={x for x in re.findall(r'href=["\']([^"\']+)',t) if re.search(r'live|nazhivo|na-jivo|online',x,re.I)}
    show(s,r[0],r[4],"M3U8",list(m)[:5],"IFRAME",list(f)[:4],"LIVE",list(lv)[:5])
