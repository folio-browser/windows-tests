# Part n: already-dark sites keep their colors (WITH a wallpaper; the light page is the control), clock details, video switch, lazy pictures in a page picture.
exec(open("look057g.py",encoding="utf8").read().split("def part_g")[0])
# Folio recolors pages only when a wallpaper (or see-through) gives it colors.
WALL="const k=new OffscreenCanvas(640,400),x=k.getContext('2d');x.fillStyle='#2255cc';x.fillRect(0,0,640,400);await FolioTheme.setWallpaper(await k.convertToBlob({type:'image/png'}));await new Promise(r=>setTimeout(r,2500));return 1"
BG="const lum=c=>{const v=(c.match(/[\d.]+/g)||[]).map(Number);return v.length>3&&v[3]===0?-1:v[0]+v[1]+v[2]};const b=getComputedStyle(document.body),h=getComputedStyle(document.documentElement);return [b.backgroundColor,h.backgroundColor,b.color,!!document.querySelector('.darkreader')||!!(document.adoptedStyleSheets||[]).length,lum(b.backgroundColor),lum(h.backgroundColor)]"
PG.update({"/darkhtml":"<title>darkhtml</title><style>html{background:#0d1117;color:#eee}</style><h1>dark on html</h1>",
"/darkmedia":"<title>darkmedia</title><style>body{background:#fff;color:#111}@media(prefers-color-scheme:dark){body{background:#111;color:#eee}}</style><h1>dark by itself</h1>",
"/lazy":"<title>lazy</title><body style='margin:0;background:#fff'>"+"".join(f"<div style='height:900px'><img loading=lazy width=300 height=200 src='/pic?{i}'></div>" for i in range(12))})
SVG="<svg xmlns='http://www.w3.org/2000/svg' width='300' height='200'><rect width='300' height='200' fill='#ff0000'/></svg>"
if '_get' not in globals(): _get=G.do_GET  # part q runs this file again: wrapping twice made it call itself for ever
def do_GET(s):
    if s.path.startswith("/pic"):
        b=SVG.encode(); s.send_response(200); s.send_header("Content-Type","image/svg+xml"); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
    else: _get(s)
G.do_GET=do_GET
def part_n(swapped):
    if swapped:
        kill(); sys.path.insert(0,"swap"); from swap import swap; rec("swapped",swap(D))
    m=fresh("n1"); m.js(WALL)
    res={}
    for p in ("light","dark","darkhtml","darkmedia"):
        m.js(HEAD+f"await open(U+'/{p}',4000);return 1"); here(m); res[p]=m.js(BG,True); shot("n-"+p)
    top=lambda v:v[4] if v[4]>=0 else v[5]
    rec("control: the light page is recolored",("ok   " if 0<=top(res["light"])<240 else "FAIL (nothing below counts) ")+str(res["light"]))
    want={"dark":(0,"rgb(16, 20, 24)"),"darkhtml":(1,"rgb(13, 17, 23)"),"darkmedia":(0,"rgb(17, 17, 17)")}
    rec("dark sites keep colors","\n".join(("ok   " if res[k][i]==w else "FAIL ")+k+" "+str(res[k]) for k,(i,w) in want.items()))
    m=fresh("n2"); m.js(HEAD+"await open('about:folio-newtab');return 1")
    run("clock after sleep",m,J("clockwake.js")); run("video switch",m,J("videosw.js"))
    # the minute change is tested in part q
    os.makedirs(r"C:\pics",exist_ok=True)
    run("page picture with lazy pictures",m,HEAD+r"""P.setBoolPref('browser.download.useDownloadDir',true);P.setIntPref('browser.download.folderList',2);P.setStringPref('browser.download.dir','C:\\pics');const t=await open(U+'/lazy');const f=await FolioActions.savePagePicture(t);if(!f)return 'FAIL nothing saved';
const bm=await createImageBitmap(new Blob([await IOUtils.read(f)])),k=new OffscreenCanvas(bm.width,bm.height),x=k.getContext('2d');x.drawImage(bm,0,0);const s=bm.height/10800,miss=[];for(let i=0;i<12;i++){const d=x.getImageData(100*s|0,(i*900+100)*s|0,1,1).data;if(!(d[0]>200&&d[1]<60))miss.push(i+1)}
return (miss.length?'FAIL':'ok  ')+' '+bm.width+'x'+bm.height+', pictures missing: '+(miss.join()||'none')""")
