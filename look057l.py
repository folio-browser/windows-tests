# Part l: dark <img> logos on a light page that Folio recolors dark become light; photos, red/white logos, filtered ones and logos on a light box stay.
import http.server as hs
CT={"svg":"image/svg+xml","png":"image/png","jpg":"image/jpeg"}
WANT={"black":1,"blackpng":1,"blue":1,"nosize":1,"other":1,"inlink":1,"late":1,"swapme":1,"red":0,"white":0,"photo":0,"cut":0,"filtered":0,"onyellow":0,"big":0}
def tag(i,src,extra="",box=""): return f"<p style='{box}'><img id={i} src='{src}' {extra}> {i}</p>"
PAGE="<!doctype html><meta charset=utf8><title>logos</title><style>body{background:#fff;color:#111;font:14px sans-serif;columns:3}p{margin:4px;padding:4px}</style>"+"".join([
 tag("black","/l/black.svg"),tag("blackpng","/l/black.png"),tag("blue","/l/blue.svg"),tag("nosize","/l/nosize.svg","width=220 height=60"),tag("other","http://127.0.0.1:8961/l/black.png"),
 "<p><a href='#'><img id=inlink src='/l/black.svg' height=30></a> inlink</p>",tag("swapme","/l/black.png"),tag("red","/l/red.svg"),tag("white","/l/white.svg","","background:#111"),tag("photo","/l/photo.jpg"),tag("cut","/l/cut.png"),
 tag("filtered","/l/black.svg","style='filter:opacity(.8)'"),tag("onyellow","/l/black.svg","","background-image:linear-gradient(#ffd400,#ffd400)"),tag("big","/l/black.svg","width=700 height=230")])+"<div id=more></div>"
class I(hs.BaseHTTPRequestHandler):
    def do_GET(s):
        p=s.path.split("?")[0]
        if p.startswith("/l/"): b=open("logos/"+os.path.basename(p),"rb").read(); t=CT[p.rsplit(".",1)[1]]
        else: b=PAGE.encode(); t="text/html"
        s.send_response(200); s.send_header("Content-Type",t); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
    def log_message(s,*a): pass
threading.Thread(target=hs.ThreadingHTTPServer(("127.0.0.1",8961),I).serve_forever,daemon=True).start()
exec(open("look057g.py",encoding="utf8").read().split("def part_g")[0])
SEE="const o={bg:getComputedStyle(document.body).backgroundColor};for(const i of document.images)o[i.id]=i.style.filter||'-';return o"
# Folio recolors pages only when a wallpaper (or see-through) gives it colors.
WALL="const k=new OffscreenCanvas(640,400),x=k.getContext('2d');x.fillStyle='#2255cc';x.fillRect(0,0,640,400);await FolioTheme.setWallpaper(await k.convertToBlob({type:'image/png'}));await new Promise(r=>setTimeout(r,2500));return 1"
def part_l(swapped):
    if swapped:
        kill(); sys.path.insert(0,"swap"); from swap import swap; rec("swapped",swap(D))
    m=fresh("l1"); m.js(WALL); m.js(HEAD+"await open('http://localhost:8961/',4000);return 1"); here(m)
    m.js("const i=document.createElement('img');i.id='late';i.src='/l/black.svg';document.getElementById('more').append(i);await new Promise(r=>setTimeout(r,1500));return 1",True)
    v=m.js(SEE,True); shot("logos-dark"); on=lambda x:"invert" in x
    dark=sum(map(int,re.findall(r"\d+",v["bg"])[:3]))<240; rec("page really recolored",("ok   " if dark else "FAIL ")+v["bg"])
    rec("logos",("ok   " if all(on(v[k])==bool(w) for k,w in WANT.items()) else "FAIL ")+f"page {v['bg']}\n"+"\n".join(("ok   " if on(v[k])==bool(w) else "FAIL ")+f"{k}: {v[k]}" for k,w in WANT.items()))
    m.js("document.getElementById('swapme').src='/l/white.svg';await new Promise(r=>setTimeout(r,1500));return 1",True); a=m.js(SEE,True)["swapme"]; rec("picture changed to a white one",("FAIL " if on(a) else "ok   ")+a)
    b=m.js("""const w=ms=>new Promise(r=>setTimeout(r,ms)),i=document.getElementById('black'),p=i.parentNode,n=i.nextSibling;i.remove();const x=document.createElement('img');x.src='/l/black.svg?again';document.getElementById('more').append(x);await w(1500);p.insertBefore(i,n);await w(600);const back=getComputedStyle(i).filter;
const j=document.getElementById('blue');window.away=j;window.awayAt=j.parentNode;j.remove();x.remove();return back""",True); rec("logo taken off the page and put back",("ok   " if on(b) else "FAIL ")+b)
    m.js("Services.prefs.setIntPref('layout.css.prefers-color-scheme.content-override',1);await new Promise(r=>setTimeout(r,500));Services.obs.notifyObservers(null,'folio-pages-changed');gBrowser.selectedBrowser.browsingContext.currentWindowGlobal.getActor('FolioPages').sendAsyncMessage('Pages:Changed');await new Promise(r=>setTimeout(r,2000));return 1")
    b=m.js("awayAt.append(away);return getComputedStyle(away).filter",True); rec("logo that was off the page when it turned light",("FAIL " if on(b) else "ok   ")+b)
    v=m.js(SEE,True); shot("logos-light"); rec("back to a light page",("ok   " if not any(on(x) for x in v.values()) and v["filtered"]=="opacity(0.8)" else "FAIL ")+str(v))
    # cost: 3000 small pictures added at once must not stall the page
    m=fresh("l2"); m.js(WALL); m.js(HEAD+"await open('http://localhost:8961/',4000);return 1"); here(m)
    rec("longest stall while 3000 pictures arrive (ms)",m.js("let last=performance.now(),worst=0,go=true;const f=()=>{const n=performance.now();worst=Math.max(worst,n-last);last=n;if(go)setTimeout(f,0)};const d=document.createElement('div');for(let i=0;i<3000;i++){const g=document.createElement('img');g.width=60;g.height=20;g.src='/l/black.svg';d.append(g)}document.body.append(d);await new Promise(r=>setTimeout(r,300));last=performance.now();f();await new Promise(r=>setTimeout(r,3000));go=false;return Math.round(worst)+' fixed '+[...d.children].filter(i=>i.style.filter).length",True))
