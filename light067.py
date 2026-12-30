"""The light look, the address bar switches and the Mods button on real Windows, on the new build (put on by Folio's own small update)."""
import sys, urllib.parse
sys.argv=["upd055.py","u"]
exec(open("upd055.py",encoding="utf-8").read().split('if "i" in part:')[0])
PAGES={"light": "<!doctype html><title>Light site</title><style>body{margin:0;font:16px sans-serif;background:#fff;color:#111}header{background:#f8f8f8;border-bottom:1px solid #ddd;padding:16px 30px;display:flex;gap:20px;align-items:center}input{padding:9px 14px;border:1px solid #ccc;border-radius:18px;background:#fff;color:#000;width:260px}button{background:#0a66ff;color:#fff;border:0;border-radius:8px;padding:9px 16px}main{padding:26px 30px;display:grid;grid-template-columns:1fr 1fr;gap:18px}.c{background:#fff;border:1px solid #e3e3e3;border-radius:12px;padding:16px;box-shadow:0 1px 4px #0002}small{color:#666}a{color:#0645ad}</style><header><b>Light site</b><input value=\"typed text\"><button>Search</button><a href=#>A link</a></header><main><div class=c><h2>Heading</h2><p>Body text with <a href=#>a link inside</a>.</p><small>Small grey note</small></div><div class=c style=\"background:#222;color:#eee\"><h2>Dark card</h2><p>White text on a dark card.</p></div><div class=c><textarea>Textarea text</textarea></div><div class=c><code>code text</code><p style=\"color:#c00\">Red warning</p></div></main>\n", "dark": "<!doctype html><title>Dark site</title><style>body{margin:0;font:16px sans-serif;background:#101114;color:#eee;padding:40px}a{color:#8ab4ff}.c{background:#1b1d22;padding:20px;border-radius:12px}input{background:#222;color:#fff;border:1px solid #444;padding:8px}</style><h1>Dark site</h1><div class=c><p>Always dark, <a href=#>a link</a></p><input value=\"typed text\"></div>\n", "dark2": "<!doctype html><title>Dark html</title><style>html{background:#0d1117}body{margin:0;font:16px sans-serif;color:#e6edf3;padding:40px}a{color:#58a6ff}</style><h1>Dark on html</h1><p>Text and <a href=#>a link</a></p><input value=\"typed text\">\n"}
class Q(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        b=PAGES.get(s.path.strip("/").replace(".html",""),"<title>Test page</title>ok").encode(); s.send_response(200); s.send_header("Content-Type","text/html; charset=utf-8"); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
    def log_message(s,*a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(("",8942),Q).serve_forever,daemon=True).start()
WALL=r"C:\Windows\Web\Wallpaper\Windows\img0.jpg"
Z="const w=Services.wm.getMostRecentWindow('navigator:browser'),d=w.document,g=w.gBrowser,P=Services.prefs,ww=ms=>new Promise(r=>w.setTimeout(r,ms));"
PROBE="(()=>{const c=content,D=c.document,g=(s,p)=>{const e=D.querySelector(s);return e?c.getComputedStyle(e)[p]:'-'};sendAsyncMessage('t:p',JSON.stringify({light:c.matchMedia('(prefers-color-scheme: light)').matches,bg:g('body','backgroundColor'),fg:g('body','color'),link:g('a','color')}))})()"
def look(url):
    m.js(Z+"g.selectedTab=g.addTrustedTab(%s);for(let i=0;i<20;i++){await ww(500);if(!g.selectedTab.hasAttribute('busy'))break}await ww(2500);"%json.dumps(url))
    a=m.js(Z+"const mm=g.selectedBrowser.messageManager;return await new Promise(r=>{const f=x=>{mm.removeMessageListener('t:p',f);r(x.data)};mm.addMessageListener('t:p',f);mm.loadFrameScript('data:,'+encodeURIComponent(%s),false);w.setTimeout(()=>r('null'),4000)})"%json.dumps(PROBE))
    try: return json.loads(a) or {}
    except Exception: return {"raw":str(a)}
lum=lambda c:sum(float(x) for x in re.findall(r"[\d.]+",c or "0 0 0")[:3])/3
m=go(r"C:\u4",'user_pref("folio.theme.wallpaper.path", %s);\nuser_pref("layout.css.prefers-color-scheme.content-override", 1);\nuser_pref("network.dns.localDomains", "other.localhost");\n'%json.dumps(WALL)); time.sleep(4)
rec("window",m.js(Z+"return [...d.documentElement.attributes].map(a=>a.name).filter(n=>n.startsWith('folio-')).join(' ')+' '+P.getStringPref('folio.theme.palette','')"))
a=look("http://localhost:8942/light.html"); c=[float(x) for x in re.findall(r"[\d.]+",a.get("bg",""))[:3]]; ok("light: a white site is tinted and stays readable",190<lum(a.get("bg"))<252 and c!=[255,255,255] and lum(a.get("fg"))<90,a); shot("a-light-site")
a=look("http://localhost:8942/dark.html"); ok("light: a dark site is left alone",lum(a.get("fg"))>180,a); shot("b-dark-site")
a=look("http://localhost:8942/dark2.html"); ok("light: a site dark on html is left alone",lum(a.get("fg"))>180,a)
look("about:folio"); rec("settings tiles",m.js(Z+"const c=g.selectedBrowser.contentDocument,v=c.defaultView,t=c.querySelector('.nav-tile'),s=v.getComputedStyle(t);return s.color+' on '+s.backgroundColor+' page '+v.getComputedStyle(c.body).backgroundColor")); shot("c-settings")
want=["Show search suggestions","Show past searches","Show pages you've visited","Show bookmarks","Show open tabs"]
got=m.js(Z+"const c=g.selectedBrowser.contentDocument;[...c.querySelectorAll('.nav-item')].find(e=>/Search/.test(e.textContent)).click();await ww(900);return [...c.querySelectorAll('button.row[role=switch]')].map(r=>r.querySelector('.row-label')?.textContent)")
ok("Settings > Search has all five switches",isinstance(got,list) and all(x in got for x in want),got); shot("d-search")
r=m.js(Z+"""for(const k of ['history','topsites','bookmark','openpage','remotetab'])P.setBoolPref('browser.urlbar.suggest.'+k,false);
const B=ChromeUtils.importESModule('resource://gre/modules/PlacesUtils.sys.mjs').PlacesUtils.bookmarks;await B.insert({parentGuid:B.unfiledGuid,url:'http://localhost:8942/x',title:'Test bookmark'});
const U=w.gURLBar;U.focus();U.value='test';U.startQuery({searchString:'test',allowAutofill:true});await ww(2500);return JSON.stringify((U.view.queryContext?.results||[]).map(x=>x.type+':'+(x.payload.title||x.payload.url||x.payload.query||'')))""")
ok("address bar, all off: only the search itself",isinstance(r,str) and r.startswith("[") and len(json.loads(r))==1,r); shot("e-address")
r=m.js(Z+"""w.gURLBar.view.close();const F=ChromeUtils.importESModule('resource:///modules/FolioMods.sys.mjs').FolioMods;await F.start();await F.refresh();await F.get('wikipedia-reader');F.setOn('wikipedia-reader',true);await ww(500);return F.active('site').map(x=>x.meta.id+' '+x.meta.version).join()""")
ok("the published Wikipedia mod installs",r=="wikipedia-reader 1.2",r); a=look("https://www.wikipedia.org/"); rec("wikipedia, light",a); shot("f-wikipedia-light")
m.js(Z+"P.setIntPref('layout.css.prefers-color-scheme.content-override',0);await ww(3000)"); shot("g-wikipedia-dark"); a=look("http://localhost:8942/light.html"); ok("dark: a white site turns dark",lum(a.get("bg"))<90 and lum(a.get("fg"))>150,a); shot("h-dark-look")
rec("script errors, light",m.js(ERR)); quit_(m); time.sleep(6); kill()
