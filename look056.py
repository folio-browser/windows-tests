"""Private build 056f on real Windows: turns the installed 0.5.4b into it (zstd differences, checked by sha256), then the new-look, session and settings tests."""
import subprocess,sys,time,os,hashlib,tarfile,threading,shutil,http.server,re
from wintest_lib import *
import wintest_lib as L
kill=lambda:(subprocess.run(["taskkill","/F","/IM","folio.exe"],capture_output=True),time.sleep(2))
kill(); shutil.copyfile("dl/New-Setup.mar","dl/shipped.exe"); subprocess.run([r"dl\shipped.exe","/S"]); time.sleep(5); kill(); D=os.path.dirname(L.EXE);
if 's' not in (sys.argv[1] if len(sys.argv)>1 else ''):
    os.makedirs("dz",exist_ok=True); tarfile.open("dl/w056f.tar").extractall("dz",filter="data"); tarfile.open("dl/w056g.tar").extractall("dz",filter="data")
    z=shutil.which("zstd") or r"C:\Program Files\Git\usr\bin\zstd.exe"; bad=[]
    for l in open("dz/SUMS"):
        h,f=l.split(); p=os.path.join(D,*f.split("/")); s="dz/"+f.replace("/","_")+".zst"
        if os.path.exists(s):
            r=subprocess.run([z,"-d","-f","--long=28","--memory=1024MB","--patch-from="+p,s,"-o","dz/new"],capture_output=True,text=True)
            if r.returncode: bad.append(f+": "+r.stderr[-200:]); continue
            shutil.copyfile("dz/new",p)
        else: shutil.copyfile("dz/"+f,p)
        if hashlib.sha256(open(p,"rb").read()).hexdigest()!=h: bad.append(f+": wrong sum")
    rec("patched",bad or "all 6 files match"); assert not bad
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        n=re.sub(r"\W+"," ",s.path).strip(); b=f"<!doctype html><title>{n}</title><h1>{n}</h1>".encode()
        s.send_response(200); s.send_header("Content-Type","text/html"); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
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
for tag in "de":
    if tag in part:
        kill(); names="quit_two close_main_then_second close_main_use_second_then_close close_second_then_main close_main_then_little kill_with_two".split() if tag=="d" else "close_main_little_stays_new_window close_main_popup_stays_new_window close_main_then_popup kill_after_main_closed kill_little_only".split()
        r=subprocess.run([sys.executable,"-u","look056/seslab_win.py",L.EXE,r"C:\ses",*names],capture_output=True,text=True,encoding="utf8",errors="replace"); rec("sessions "+tag,(r.stdout+r.stderr[-600:])); kill()
