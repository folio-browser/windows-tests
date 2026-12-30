#!/usr/bin/env python3
"""Do tabs and sign-ins survive? Every scenario runs on its own throwaway profile, on a hidden screen, and never touches a real one.
seslab.py BIN OUTDIR [scenario ...]     FN_DISPLAY=:187 (default)
Each scenario: open main window (6 tabs, one pinned) + other windows, end the browser some way, start it again, count main's tabs + cookies."""
import socket,json,time,subprocess,os,sys,shutil,signal,http.server,threading
BIN,OUT=sys.argv[1:3]; PICK=sys.argv[3:]; PORT=2971; WEB=8977; DSP=os.environ.get("FN_DISPLAY",":187")
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        s.send_response(200); s.send_header("Content-Type","text/html")
        if "login" in s.path:
            s.send_header("Set-Cookie","keep=1; Max-Age=8640000; Path=/"); s.send_header("Set-Cookie","sess=1; Path=/")
        s.end_headers(); s.wfile.write(f"<title>{s.path}</title><h1>{s.path}</h1>".encode())
    def log_message(*a):pass
class Srv(http.server.ThreadingHTTPServer): allow_reuse_address=True
try: srv=Srv(("127.0.0.1",WEB),H)
except OSError: srv=None # another lab serves the same pages
if srv: threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f"http://localhost:{WEB}/"
class Fx:
    def __init__(s,prof,args=(),prefs=(),pre=None):
        s.prof=prof; os.makedirs(prof,exist_ok=True)
        L={"remote.prefs.recommended":False,"marionette.port":PORT,"folio.welcome.completed":True,"folio.seethrough":False,"browser.shell.checkDefaultBrowser":False,"browser.sessionstore.interval":3000,"app.update.auto":False,"folio.blocker.enabled":False}
        L.update(dict(prefs)); open(prof+"/user.js","w").write("".join(f'user_pref("{k}", {json.dumps(v)});\n' for k,v in L.items()))
        env=dict(os.environ,MOZ_REMOTE_ALLOW_SYSTEM_ACCESS="1",DISPLAY=DSP,GDK_BACKEND="x11",MOZ_ENABLE_WAYLAND="0"); env.pop("WAYLAND_DISPLAY",None); env.pop("DBUS_SESSION_BUS_ADDRESS",None)
        for k in("CONFIG","DATA","CACHE","STATE"): env[f"XDG_{k}_HOME"]=prof+"/../xdg/"+k; os.makedirs(env[f"XDG_{k}_HOME"],exist_ok=True)
        s.env=env; s.p=subprocess.Popen((pre or [])+[BIN,"--wait-for-browser","--marionette","--no-remote","-profile",prof,*args],env=env,stdout=open(prof+".log","a"),stderr=subprocess.STDOUT,start_new_session=True)
        for _ in range(120):
            time.sleep(.5)
            try: s.js("return 1"); break
            except OSError: pass
        time.sleep(3.5)
    def js(s,code):
        c=socket.create_connection(("127.0.0.1",PORT),timeout=40); f=c.makefile("rb")
        def rd():
            n=b""
            while (ch:=f.read(1))!=b":":
                if not ch: raise EOFError
                n+=ch
            return json.loads(f.read(int(n)))
        def call(i,n,p):
            b=json.dumps([0,i,n,p]).encode(); c.sendall(str(len(b)).encode()+b":"+b)
            while (r:=rd())[0]!=1: pass
            return r
        rd(); call(1,"WebDriver:NewSession",{"capabilities":{}}); call(2,"Marionette:SetContext",{"value":"chrome"})
        r=call(3,"WebDriver:ExecuteAsyncScript",{"script":"const done=arguments[arguments.length-1];const wins=()=>[...Services.wm.getEnumerator('navigator:browser')];const main=()=>wins().find(w=>w._main)||wins()[0];const sleep=ms=>new Promise(r=>setTimeout(r,ms));const P=Services.scriptSecurityManager.getSystemPrincipal();const {setTimeout:later}=ChromeUtils.importESModule('resource://gre/modules/Timer.sys.mjs');(async()=>{"+code+"})().then(v=>done(v===undefined?null:v),e=>done('ERR '+e+e.stack))","args":[],"scriptTimeout":30000})
        try: call(4,"WebDriver:DeleteSession",{})
        except Exception: pass
        c.close()
        if r[2]: raise RuntimeError(str(r[2])[:300])
        v=r[3]["value"]
        if isinstance(v,str) and v.startswith("ERR"): raise RuntimeError(v[:400])
        return v
    def setup(s):
        return s.js(f"const w=wins()[0];w._main=true;for(const p of ['login','a','b','c','d']){{w.gBrowser.addTab('{U}'+p,{{triggeringPrincipal:P}});await sleep(150)}}const t=w.gBrowser.addTab('{U}pin',{{triggeringPrincipal:P}});await sleep(900);w.gBrowser.pinTab(t);w.gBrowser.selectedTab=w.gBrowser.tabs.find(t=>t.linkedBrowser.currentURI.spec.endsWith('/a'));await sleep(4500);return w.gBrowser.tabs.length")
    def second(s,n=1): return s.js(f"const w=main();const n=w.OpenBrowserWindow();await new Promise(r=>n.addEventListener('load',r,{{once:true}}));await sleep(2500);n.gBrowser.selectedBrowser.fixupAndLoadURIString('{U}second',{{triggeringPrincipal:P}});await sleep(4000);return wins().length")
    def little(s): return s.js(f"const L=ChromeUtils.importESModule('resource:///modules/FolioLittle.sys.mjs').FolioLittle;L.open('{U}little',{{opener:main()}});await sleep(5000);return wins().map(w=>w.document.documentElement.hasAttribute('folio-little'))")
    def popup(s): return s.js(f"const w=main();w.openDialog('chrome://browser/content/browser.xhtml','_blank','chrome,dialog=no,location,width=500,height=500,resizable','{U}popup');await sleep(4500);return wins().map(w=>!w.toolbar.visible)")
    def close(s,which): # the way the X button does it
        s.js("const L=x=>x.document.documentElement.hasAttribute('folio-little');const w=%s;later(()=>w.BrowserCommands.tryToCloseWindow(),300);"%{"main":"main()","other":"wins().find(x=>!x._main)"}[which]); time.sleep(3.5)
    def quit(s):
        s.js("later(()=>Services.startup.quit(Ci.nsIAppStartup.eAttemptQuit),300)"); s.gone()
    def gone(s,t=25):
        try: s.p.wait(t); return True
        except subprocess.TimeoutExpired: print("  (did not close by itself in time)",flush=True); s.kill(); return False
    def kill(s):
        subprocess.run(["taskkill","/F","/T","/IM","folio.exe"],capture_output=True); s.p.wait(30); time.sleep(2)
    def count(s):
        return s.js("await sleep(1500);const o={wins:[]};for(const w of wins())o.wins.push((w.document.documentElement.hasAttribute('folio-little')?'little:':'')+w.gBrowser.tabs.map(t=>{let u='?';try{u=JSON.parse(w.SessionStore.getTabState(t)).entries.at(-1)?.url||t.linkedBrowser.currentURI.spec}catch(e){}return (t.pinned?'*':'')+u.replace(/^https?:..localhost:\\d+/,'')}).join(' '));o.cookies=Services.cookies.getCookiesFromHost('localhost',{}).map(c=>c.name).sort().join('+');return o")
SC={}

def sc(f): SC[f.__name__]=f; return f
@sc
def quit_two(f): f.second(); f.quit()
@sc
def close_main_then_second(f): f.second(); f.close("main"); f.close("other"); f.gone()
@sc
def close_main_use_second_then_close(f):
    f.second(); f.close("main"); f.js(f"const w=wins()[0];w.gBrowser.selectedTab=w.gBrowser.addTab('{U}later',{{triggeringPrincipal:P}});await sleep(5000)"); f.close("other"); f.gone()
@sc
def close_second_then_main(f): f.second(); f.close("other"); f.close("main"); f.gone()
@sc
def close_main_then_little(f): f.little(); f.close("main"); f.close("other"); f.gone()
@sc
def close_main_little_stays_new_window(f):
    f.little(); f.close("main"); f.js("const w=wins()[0];w.OpenBrowserWindow({private:false});await sleep(5000)"); f.quit()
@sc
def close_main_popup_stays_new_window(f):
    f.popup(); f.close("main"); f.js("const w=wins()[0];w.OpenBrowserWindow({private:false});await sleep(5000)"); f.quit()
@sc
def close_main_then_popup(f): f.popup(); f.close("main"); f.close("other"); f.gone()
@sc
def kill_with_two(f): f.second(); time.sleep(4); f.kill()
@sc
def kill_after_main_closed(f): f.second(); f.close("main"); time.sleep(5); f.kill()
@sc
def kill_little_only(f): f.little(); f.close("main"); time.sleep(5); f.kill()
if __name__=="__main__":
    want={"/login","/a","/b","/c","/d","*/pin"}; bad=0
    for n in PICK or SC:
        d=f"{OUT}/{n}"; shutil.rmtree(d,ignore_errors=True); f=g=None
        try:
            f=Fx(d+"/profile"); f.setup(); SC[n](f); g=Fx(d+"/profile"); c=g.count(); have=set(" ".join(c["wins"]).split()); lost=want-have
            ok=not lost and "keep" in c["cookies"]; bad+=not ok
            print("PASS" if ok else "FAIL",n,"| lost:",sorted(lost) or "-","| cookies",c["cookies"] or "NONE","|",c["wins"],flush=True)
        except Exception as e: bad+=1; print("ERROR",n,repr(e)[:300],flush=True)
        finally:
            for x in(f,g):
                if x and x.p.poll() is None: x.kill()
    sys.exit(bad>0)
