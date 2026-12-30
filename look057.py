"""Test build 066k (0.5.5 candidate, full build) on real Windows: turns the installed 0.5.4b into it (zstd differences, checked by sha256), then the new-look, session and settings tests."""
import subprocess,sys,time,os,hashlib,tarfile,threading,shutil,http.server,re
from wintest_lib import *
import wintest_lib as L
kill=lambda:(subprocess.run(["taskkill","/F","/IM","folio.exe"],capture_output=True),time.sleep(2))
kill(); shutil.copyfile("dl/New-Setup.mar","dl/shipped.exe"); subprocess.run([r"dl\shipped.exe","/S"]); time.sleep(5); kill(); D=os.path.dirname(L.EXE);
if 's' not in (sys.argv[1] if len(sys.argv)>1 else ''):
    z=shutil.which("zstd") or r"C:\Program Files\Git\usr\bin\zstd.exe"; bad=[]
    # w066f = public 0.5.4b -> 066f, w066g = 066f -> 066g, w066j = 066g -> 066j, w066k = 066j -> 066k: one after the other
    for t in ("w066f","w066g","w066j","w066k"):
        dz="dz-"+t; os.makedirs(dz,exist_ok=True); tarfile.open("dl/"+t+".tar").extractall(dz,filter="data")
        for l in open(dz+"/SUMS"):
            h,f=l.split(); p=os.path.join(D,*f.split("/")); s=dz+"/"+f.replace("/","_")+".zst"
            if os.path.exists(s):
                r=subprocess.run([z,"-d","-f","--long=28","--memory=1024MB","--patch-from="+p,s,"-o",dz+"/new"],capture_output=True,text=True)
                if r.returncode: bad.append(f+": "+r.stderr[-200:]); continue
                shutil.copyfile(dz+"/new",p)
            else: os.makedirs(os.path.dirname(p),exist_ok=True); shutil.copyfile(dz+"/"+f,p)
            if hashlib.sha256(open(p,"rb").read()).hexdigest()!=h: bad.append(t+" "+f+": wrong sum")
    rec("patched",bad or "all files match"); assert not bad
HITS=[]
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        n=re.sub(r"\W+"," ",s.path).strip(); b=f"<!doctype html><title>{n}</title><h1>{n}</h1>".encode()
        if s.path.startswith("/a.js"): HITS.append(s.headers.get("Host","").split(":")[0]); b=b"window.ok=1"
        s.send_response(200); s.send_header("Content-Type","text/javascript" if s.path.startswith("/a.js") else "text/html"); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
    def log_message(s,*a): pass
for p in (8941,8942,8931): threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1",p),H).serve_forever,daemon=True).start()
J=lambda n:open("look056/"+n,encoding="utf8").read()
MOTION='m' in (sys.argv[1] if len(sys.argv)>1 else '')
def fresh(prof,prefs=""):
    kill(); L.PROF="C:\\"+prof; os.makedirs(L.PROF,exist_ok=True); m=start(); m.js("Services.prefs.setBoolPref('browser.shell.checkDefaultBrowser',false);Services.prefs.setBoolPref('folio.seethrough',false);"+prefs+"return 1"); rec('reduced motion on this PC '+prof,m.js(W+"const b=w.matchMedia('(prefers-reduced-motion: reduce)').matches;if(MOTION){Services.prefs.setIntPref('ui.prefersReducedMotion',0);await wait(500)}return b+' -> '+w.matchMedia('(prefers-reduced-motion: reduce)').matches".replace('MOTION',str(MOTION).lower()))); time.sleep(1); return m
def run(k,m,js):
    try: rec(k,m.js(js))
    except Exception as e: rec(k,"SCRIPT ERROR "+str(e)[:300])
part=sys.argv[1] if len(sys.argv)>1 else "abc"
if "a" in part:
    m=fresh("p1"); rec("build",m.js("return Services.appinfo.appBuildID+' '+Services.appinfo.OS")); rec("demo",m.js(J("demo.js"))); shot("1-full"); run("jump full",m,J("jump.js")); run("switcher",m,J("sw2.js"))
if "a" in part:
    m=fresh("p1b"); m.js(J("demo.js")); run("closing",m,J("newlook-close.js"))
if "b" in part:
    m=fresh("p2","Services.prefs.setBoolPref('folio.sidebar.icons',true);"); m.js(J("demo.js")); shot("2-icons"); run("jump icons",m,J("jump.js"))
if "b" in part:
    m=fresh("p3"); run("undo",m,J("undo-close.js"))
if "b" in part:
    m=fresh("p4"); run("leave split",m,J("leave-split.js"))
if "c" in part:
    m=fresh("p5"); run("settings search",m,J("srch.js")); shot("3-settings"); run("suggestions pref",m,"return Services.prefs.getBoolPref('browser.search.suggest.enabled')")
if "c" in part:
    m=fresh("p6"); run("window buttons",m,J("t.js")); shot("4-buttons")
if "p" in part:
    exec(open("look057p.py",encoding="utf8").read()); passwords("0.5.4b" if "s" in part else "057a")
if "f" in part:
    m=fresh("p7"); src=J("undo-folder-split.js"); hd='for(const how of ["folder","others"])'; assert hd in src
    for how in ("folder","others"): run("undo folder with a split: "+how,m,src.replace(hd,'for(const how of ["'+how+'"])'))
if "g" in part:
    exec(open("look057g.py",encoding="utf8").read()); part_g()
if "h" in part:
    exec(open("look057h.py",encoding="utf8").read()); part_h()
if "k" in part:
    exec(open("look057k.py",encoding="utf8").read()); part_k()
if "t" in part:
    exec(open("look057t.py",encoding="utf8").read()); part_t()
if "l" in part:
    exec(open("look057l.py",encoding="utf8").read()); part_l("o" not in part)
if "n" in part:
    exec(open("look057n.py",encoding="utf8").read()); part_n("o" not in part)
if "q" in part:
    exec(open("look057q.py",encoding="utf8").read()); part_q("o" not in part)
if "v" in part:
    exec(open("look057v.py",encoding="utf8").read()); part_v()
if "w" in part:
    exec(open("look057w.py",encoding="utf8").read()); part_w()
if "y" in part:
    exec(open("look057y.py",encoding="utf8").read()); part_y()
if "z" in part:
    exec(open("look057z.py",encoding="utf8").read()); part_z("o" in part)
if "x" in part:
    exec(open("look057x.py",encoding="utf8").read()); part_x()
if "r" in part:
    exec(open("look057r.py",encoding="utf8").read()); part_r()
if "i" in part:
    exec(open("look057i.py",encoding="utf8").read()); part_i()
if "u" in part:
    exec(open("look057u.py",encoding="utf8").read()); part_u()
for tag in "de":
    if tag in part:
        kill(); names="quit_two close_main_then_second close_main_use_second_then_close close_second_then_main close_main_then_little kill_with_two".split() if tag=="d" else "close_main_little_stays_new_window close_main_popup_stays_new_window close_main_then_popup kill_after_main_closed kill_little_only".split()
        r=subprocess.run([sys.executable,"-u","look056/seslab_win.py",L.EXE,r"C:\ses",*names],capture_output=True,text=True,encoding="utf8",errors="replace"); rec("sessions "+tag,(r.stdout+r.stderr[-600:])); kill()
if "T" in part:
    # Arabic tab titles (long ones keep their beginning) and the Settings menu in light mode with see-through on
    m=fresh("ft"); run("T build",m,"return Services.appinfo.appBuildID")
    run("T titles",m,W+"""const g=w.gBrowser,d=w.document,p=Services.scriptSecurityManager.getSystemPrincipal();
const AL='\u0645\u0644\u0627\u062d\u0638\u0627\u062a \u0645\u062d\u0627\u0636\u0631\u0629 \u0627\u0644\u0634\u0628\u0643\u0627\u062a \u0627\u0644\u064a\u0648\u0645 \u0641\u064a \u0627\u0644\u062c\u0627\u0645\u0639\u0629 \u0645\u0639 \u0627\u0644\u0623\u0645\u062b\u0644\u0629',AS='\u0628\u062d\u062b',EL='A long English title that does not fit in here at all, really',ES='News';
const t=g.addTab('data:text/html,<title>News</title>x',{triggeringPrincipal:p});g.selectedTab=t;await wait(2000);const x=[...d.querySelectorAll('.folio-side-tab-title')].at(-1),out=[];
for(const [n,s] of [['AL',AL],['AS',AS],['AL',AL],['ES',ES],['AS',AS],['EL',EL],['AS',AS],['ES',ES],['EL',EL],['AL',AL]]){t.setAttribute('label',s);g._tabAttrModified(t,['label']);await wait(500);
const c=x.hasAttribute('cut'),o=x.scrollWidth>x.clientWidth,r=x.hasAttribute('rtl');out.push((x.getAttribute('value')===s&&c===o&&r===(n[0]==='A')&&c===(n[1]==='L')?'ok ':'BAD ')+n+' rtl='+r+' cut='+c+' over='+o)}return out.join(' | ')"""); shot("T-titles")
    for n,l in (("light",1),("dark",0)):
        run("T menu "+n,m,W+"const g=w.gBrowser,p=Services.scriptSecurityManager.getSystemPrincipal();Services.prefs.setIntPref('layout.css.prefers-color-scheme.content-override',"+str(l)+");Services.prefs.setBoolPref('folio.seethrough',true);g.selectedTab=g.addTab('about:folio',{triggeringPrincipal:p});await wait(4000);const c=g.selectedBrowser.contentDocument,e=c.querySelector('.nav-item:not([aria-current])'),v=c.defaultView;return [...c.documentElement.attributes].map(a=>a.name).join(',')+' text '+v.getComputedStyle(e).color+' icon '+v.getComputedStyle(e.querySelector('.nav-tile')).color+' root '+[...w.document.documentElement.attributes].map(a=>a.name).filter(a=>a.startsWith('folio-')).join(',')"); shot("T-menu-"+n)
if "K" in part:
    # light and dark: see-through, own wallpaper, open menus. Essentials and tab names must stay readable.
    m=fresh("fk"); run("K build",m,"return Services.appinfo.appBuildID")
    run("K demo",m,W+"""const g=w.gBrowser,p=Services.scriptSecurityManager.getSystemPrincipal();Services.prefs.setStringPref("folio.essentials.urls",JSON.stringify([["https://one.example/",[255,0,51]],["https://two.example/",[37,211,102]],["https://three.example/",[90,140,250]],["https://four.example/",[255,120,40]],["https://five.example/",[120,80,200]],["https://six.example/",[60,60,70]]].map(([url,color])=>({url,color}))));
for(const t of ["Lecture notes","Folio changelog"])g.addTab("data:text/html,<title>"+t+"</title>",{triggeringPrincipal:p});g.selectedTab=g.addTab("about:newtab",{triggeringPrincipal:p});await wait(2500);return g.tabs.length""")
    for n,l,see,wall in (("glass-light",1,"true",0),("glass-dark",0,"true",0),("own-light",1,"false",1),("own-dark",0,"false",1),("plain-light",1,"false",0)):
        run("K "+n,m,W+"const P=Services.prefs,d=w.document;P.setIntPref('layout.css.prefers-color-scheme.content-override',"+str(l)+");P.setBoolPref('folio.seethrough',"+see+");"+("P.setStringPref('folio.theme.wallpaper.path','C:\\\\Windows\\\\Web\\\\Wallpaper\\\\Windows\\\\img0.jpg');" if wall else "P.clearUserPref('folio.theme.wallpaper.path');")+"await wait(3000);const q=s=>{const e=d.querySelector(s);return e?w.getComputedStyle(e).color+' op '+w.getComputedStyle(e).opacity:'none'};return [...d.documentElement.attributes].map(a=>a.name).filter(a=>a.startsWith('folio-')).join(',')+' | letter '+q('.folio-ess-letter')+' | tab '+q('.folio-side-tab-title')+' | space '+q('#folio-space-name')+' | palePage '+P.getBoolPref('folio.glass.palePage',false)+' | wall '+P.getStringPref('folio.theme.wallpaper.path','')"); shot("K-"+n)
        if n in ("glass-light","glass-dark"):
            run("K menu "+n,m,W+"const d=w.document,t=[...d.querySelectorAll('.folio-side-tab')].at(-1),b=t.getBoundingClientRect(),u=w.windowUtils;u.sendMouseEvent('mousedown',b.x+40,b.y+10,2,1,0);u.sendMouseEvent('contextmenu',b.x+40,b.y+10,2,1,0);u.sendMouseEvent('mouseup',b.x+40,b.y+10,2,1,0);await wait(1200);return [...d.querySelectorAll('menupopup,panel,.folio-menu')].filter(e=>e.state==='open'||(e.classList.contains('folio-menu')&&e.getClientRects().length)).map(e=>(e.id||e.className)+' text '+w.getComputedStyle(e).color+' bg '+w.getComputedStyle(e).backgroundColor).join(' | ')||'no menu open'"); shot("K-menu-"+n)
            run("K menu shut "+n,m,W+"const d=w.document;for(const e of d.querySelectorAll('menupopup,panel'))if(e.state==='open')e.hidePopup();d.querySelectorAll('.folio-menu').forEach(e=>e.remove());await wait(400);return 1")
