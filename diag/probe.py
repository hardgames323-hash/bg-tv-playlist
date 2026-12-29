import re,urllib.request,urllib.error
from urllib.parse import urljoin
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36"
def get(u,ref=None,ua=UA):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":ua,**({"Referer":ref} if ref else {})}),timeout=12)
        return r.status,r.read(600000).decode("utf8","ignore").replace("\\/","/"),r.geturl()
    except urllib.error.HTTPError as e:return e.code,"",u
    except Exception as e:return repr(e)[:80],"",u
for n,u,ref in [("Nova","https://i.cdn.bg/live/0OmMKJ4SgY","https://nova.bg/live"),("Bloomberg","https://i.cdn.bg/live/dgKe3XWkDu","https://www.bloombergtv.bg/video"),("BNT1","https://i.cdn.bg/live/4eViE8vGzI","https://tv.bnt.bg/bnt1"),
 ("7/8","https://vplayer.sedemosmi.tv/play/video/live/0/0/hls/aHR0cHM6Ly9zZWRlbW9zbWkudHYvd3AtY29udGVudC9wbHVnaW5zL2VsZW1lbnRvci9hc3NldHMvaW1hZ2VzL3BsYWNlaG9sZGVyLnBuZw/1/","https://sedemosmi.tv/live/"),
 ("Evrokom","https://eurocom.bg/live","https://eurocom.bg/")]:
    c,t,b=get(u,ref); m=sorted(set(re.findall(r'(?:https?:)?//[^"\'\s<>]+\.m3u8[^"\'\s<>]*',t)))
    print("##",n,c,len(t),"m3u8:",[re.sub(r'=[^&]{6,}','=<redacted>',x) for x in m],"iframes:",re.findall(r'<iframe[^>]+src=["\']([^"\']+)',t)[:3],"scripts:",re.findall(r'<script[^>]+src=["\']([^"\']+)',t)[:4])
    for x in m[:1]:
        x=urljoin(b,x)
        for k,r,a in (("with referer",u,UA),("plain ExoPlayer",None,"ExoPlayerLib/2.19.1"),("no query string",None,UA)):
            y=x.split("?")[0] if k=="no query string" else x
            c2,t2,_=get(y,r,a);print("  ",k,c2,"EXTM3U" in t2)
c,t,_=get("https://ektzarevets.invivo.bg/EVROKOM_HD/tracks-v1a1/mono.m3u8",None,"ExoPlayerLib/2.19.1");print("## Evrokom playlist without referer",c,len(t))
