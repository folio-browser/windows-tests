"""0.5.4b -> 0.5.5 candidate on real Windows. Public 0.5.4b with a FULL profile (bookmarks, spaces, Essentials, folders, tabs, a sign-in
cookie, settings) -> Folio's own updater with the small patch from a local feed (updC.xml) -> everything must still be there. Then the
new installer (public Setup unpacked, core + setup.exe replaced by the new ones) over public 0.5.4b and on a clean computer.
Files: dl/New-Setup.mar (public 0.5.4b installer), dl/wupd.tar (partial.mar, updC.xml, NEW_BID, setup.exe, uninstall/helper.exe)."""
import glob, json, os, re, shutil, subprocess, sys, tarfile, threading, time, http.server
from wintest_lib import *
import wintest_lib as L
os.makedirs("sx64",exist_ok=True); tarfile.open("dl/wupd.tar").extractall("sx64",filter="data")
NEW_BID=open("sx64/NEW_BID").read().strip(); D=r"C:\Program Files\Folio"
kill=lambda:(subprocess.run(["taskkill","/F","/IM","folio.exe"],capture_output=True),time.sleep(3))
def bid():
    try: return open(D+r"\application.ini").read().split("BuildID=")[1].split()[0]
    except Exception as e: return "ERR %s"%e
def ok(n,c,i=""): rec(("PASS " if c else "FAIL ")+n,i if i!="" else bool(c))
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        n=re.sub(r"\W+"," ",s.path).strip(); b=f"<!doctype html><title>{n}</title><h1>{n}</h1>".encode(); s.send_response(200)
        if s.path=="/login": s.send_header("Set-Cookie","sid=keepme; Max-Age=8640000; Path=/")
        s.send_header("Content-Type","text/html"); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
    def log_message(s,*a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1",8941),H).serve_forever,daemon=True).start()
def policy(url):
    pol=D+r"\distribution\policies.json"; d=json.load(open(pol)) if os.path.exists(pol) else {}
    d.setdefault("policies",{})["AppUpdateURL"]=url; os.makedirs(os.path.dirname(pol),exist_ok=True); json.dump(d,open(pol,"w"))
def go(prof,extra=""):
    L.PROF=prof; os.makedirs(prof,exist_ok=True)
    open(prof+r"\user.js","w").write('user_pref("folio.welcome.completed", true);\nuser_pref("app.update.log", true);\nuser_pref("folio.updates.check", false);\nuser_pref("browser.shell.checkDefaultBrowser", false);\n'+extra)
    subprocess.Popen([EXE,"-no-remote","-profile",prof,"--marionette","--remote-allow-system-access"],env=dict(os.environ,MOZ_REMOTE_ALLOW_SYSTEM_ACCESS="1"))
    time.sleep(15); m=M(); time.sleep(5); return m
X="const w=Services.wm.getMostRecentWindow('navigator:browser'),S=w.FolioSidebar,P=Services.prefs,g=w.gBrowser,ww=ms=>new Promise(r=>w.setTimeout(r,ms)),sp=Services.scriptSecurityManager.getSystemPrincipal(),B=ChromeUtils.importESModule('resource://gre/modules/PlacesUtils.sys.mjs').PlacesUtils;"
MAKE=X+"""const U='http://127.0.0.1:8941';
const f=await B.bookmarks.insert({parentGuid:B.bookmarks.toolbarGuid,type:2,title:'Uni'});for(let i=0;i<12;i++)await B.bookmarks.insert({parentGuid:i<4?f.guid:B.bookmarks.toolbarGuid,title:'bm'+i,url:U+'/bm'+i});
S.setSpaces([{id:'s0',name:'Personal'},{id:'s1',name:'Work'}]);S.setEssEntries([{url:U+'/ess1',color:[192,57,43]},{url:U+'/ess2',color:[41,128,185]}]);
const add=async p=>{const t=g.addTab(U+p,{triggeringPrincipal:sp});await ww(500);return t};
await add('/login');await add('/plain');const ft=await add('/infolder');S.setFolders([{id:'f1',name:'Reading',spaceId:'s0',open:true}]);S.setTabFolder(ft,'f1');/* empty folders are removed at once: tab first */S.setTabSpace(await add('/work1'),'s1');g.pinTab&&0;
P.setStringPref('folio.newtab.clockFace','flip');P.setBoolPref('folio.sidebar.right',true);await ww(4000);return 'made'"""
READ=X+"""const bms=[];const walk=async g0=>{const r=await B.promiseBookmarksTree(g0);const go=(n,p)=>{for(const c of n.children||[]){bms.push(p+'/'+c.title);go(c,p+'/'+c.title)}};go(r,'')};await walk(B.bookmarks.toolbarGuid);
const j=x=>JSON.stringify(x);return {build:Services.appinfo.appBuildID,bookmarks:bms.join('|'),spaces:S.spaces().map(s=>s.name).join('|'),essentials:S.essEntries().map(e=>e.url).join('|'),folders:S.folders().map(f=>f.name).join('|'),
tabs:[...g.tabs].filter(t=>!S.isNewTabPage(t)).map(t=>(t.linkedBrowser.currentURI.spec==='about:blank'?(w.SessionStore.getTabState(t).match(/http:[^"]*/)||['?'])[0]:t.linkedBrowser.currentURI.spec)+' '+S.tabSpace(t)+' '+(S.tabFolder(t)||'-')).filter(x=>x.includes('8941')).sort().join('|'),
cookie:Services.cookies.getCookiesFromHost('127.0.0.1',{}).map(c=>c.name+'='+c.value).join(),clock:P.getStringPref('folio.newtab.clockFace',''),right:P.getBoolPref('folio.sidebar.right',false),version:P.getStringPref('folio.version','')}"""
ERR=X+"return Services.console.getMessageArray().map(x=>String(x.message||x)).filter(x=>/folio/i.test(x)&&/JavaScript Error/.test(x)).slice(-5).join('\\n')||'none'"
def same(tag,a,b):
    if not isinstance(b,dict): ok(tag,False,str(b)[:400]); return
    for k in a:
        if k not in("build","version"): ok(f"{tag}: {k}",a[k]==b[k],b[k] if a[k]==b[k] else {"before":a[k],"after":b[k]})
def quit_(m,restart=False):
    try: m.js("Services.startup.quit(Ci.nsIAppStartup.eAttemptQuit"+(" | Ci.nsIAppStartup.eRestart" if restart else "")+"); return 1")
    except Exception: pass
def running(): return subprocess.run(["tasklist","/FI","IMAGENAME eq folio.exe","/FO","CSV","/NH"],capture_output=True,text=True).stdout.lower().count("folio.exe")
def update(m):
    m.js(X+"const {AppUpdater}=ChromeUtils.importESModule('resource://gre/modules/AppUpdater.sys.mjs');const au=new AppUpdater();w.__au=au;const N=Object.fromEntries(Object.entries(AppUpdater.STATUS).map(([k,v])=>[v,k]));w.__last='';au.addListener(s=>{w.__last=N[s]||String(s);if(w.__last==='DOWNLOAD_AND_INSTALL')au.allowUpdateDownload()});au.check();return 1")
    st="";t0=time.time()
    while time.time()-t0<240:
        time.sleep(4); st=m.js(X+"return w.__last")
        if st in("READY_FOR_RESTART","DOWNLOAD_FAILED","NO_UPDATES_FOUND","CHECKING_FAILED","INTERNAL_ERROR","NO_UPDATER","MANUAL_UPDATE","UNSUPPORTED_SYSTEM"): break
    return st
part=sys.argv[1] if len(sys.argv)>1 else "ui"
# The runner starts with dl/Folio-Setup.exe, an internal build of the same day: take it off and put the real public installer on.
PUB=r"dl\Public-Setup.exe"; shutil.copy(r"dl\New-Setup.mar",PUB); kill()
if os.path.exists(D+r"\uninstall\helper.exe"): subprocess.run([D+r"\uninstall\helper.exe","/S"],timeout=200); time.sleep(25)
subprocess.run([PUB,"/S"],timeout=300); time.sleep(8); kill(); OLD=bid(); ok("starts from the public 0.5.4b",OLD=="20261222234855",OLD)
if OLD!="20261222234855": sys.exit("wrong start build")
P1=r"C:\u1"
# A fresh runner has the PUBLIC 0.5.4b installed (workflow: dl/Folio-Setup.exe)
os.makedirs("srv",exist_ok=True); shutil.copy("sx64/partial.mar","srv"); shutil.copy("sx64/updC.xml","srv/update.xml")
subprocess.Popen([sys.executable,"-m","http.server","8765","--bind","127.0.0.1"],cwd="srv"); policy("http://127.0.0.1:8765/update.xml")
m=go(P1); rec("make",m.js(MAKE)); quit_(m); time.sleep(8); kill()
m=go(P1); before=m.js(READ); rec("before",before)
t0=time.time(); st=update(m); ok("update downloads and is ready",st=="READY_FOR_RESTART",f"{st} in {time.time()-t0:.0f}s"); shot("1-ready"); quit_(m,True); time.sleep(60)
ok("files are the new build",bid()==NEW_BID,bid()); ok("Folio came back by itself",running()>0,running()); shot("2-after"); kill()
for f in glob.glob(r"C:\ProgramData\Mozilla*\updates\*\updates\*")+glob.glob(r"C:\ProgramData\Mozilla*\updates\*\updates\0\*"):
    if os.path.isfile(f) and f.endswith((".log",".status")): rec("file "+f[-60:],open(f,errors="ignore").read()[-300:])
m=go(P1); after=m.js(READ); ok("running program is the new build",isinstance(after,dict) and after["build"]==NEW_BID,after.get("build") if isinstance(after,dict) else after)
ok("About shows its version",isinstance(after,dict) and after["version"]=="0.5.5b",after.get("version") if isinstance(after,dict) else ""); same("after the update",before,after); rec("script errors",m.js(ERR)); shot("3-kept")
st=update(m); ok("no second update offered",st=="NO_UPDATES_FOUND",st); quit_(m); time.sleep(8); kill()
for i in range(3): subprocess.Popen([EXE,"-profile",P1]); time.sleep(15); ok(f"opens and stays open {i+1}",running()>0,running()); kill()
if "i" in part:
    seven=r"C:\Program Files\7-Zip\7z.exe"; subprocess.run([seven,"x","-y","-osx",PUB],capture_output=True); rec("installer parts",os.listdir("sx"))
    pub=r"sx"; new="nx"; shutil.copytree(pub,new); shutil.rmtree(new+r"\core"); keep=set()
    for r,_,fs in os.walk(D):
        for f in fs:
            p=os.path.relpath(os.path.join(r,f),D)
            if os.path.exists(os.path.join(pub,"core",p)) or not re.match(r"(?i)uninstall\\|distribution\\|.*\.(log|bak|moz-\w+)$|install\.log|update|.*\.update_in",p): q=os.path.join(new,"core",p); os.makedirs(os.path.dirname(q),exist_ok=True); shutil.copy2(os.path.join(r,f),q)
    shutil.copy("sx64/setup.exe",new)
    if os.path.exists("sx64/uninstall/helper.exe"): os.makedirs(new+r"\core\uninstall",exist_ok=True); shutil.copy("sx64/uninstall/helper.exe",new+r"\core\uninstall\helper.exe")
    a={os.path.relpath(os.path.join(r,f),pub+r"\core") for r,_,fs in os.walk(pub+r"\core") for f in fs}; b={os.path.relpath(os.path.join(r,f),new+r"\core") for r,_,fs in os.walk(new+r"\core") for f in fs}
    rec("only in old installer",sorted(a-b)); rec("only in new installer",sorted(b-a))
    def uninst():
        h=D+r"\uninstall\helper.exe"
        if os.path.exists(h): subprocess.run([h,"/S"],timeout=200); time.sleep(25)
    uninst(); ok("uninstall removes the program",not os.path.exists(EXE)); 
    subprocess.run([PUB,"/S"],timeout=300); time.sleep(8); kill(); ok("public version is back",bid()==OLD,bid())
    P2=r"C:\u2"; m=go(P2); m.js(MAKE); quit_(m); time.sleep(8); kill(); m=go(P2); before=m.js(READ); quit_(m); time.sleep(8); kill()
    subprocess.run([new+r"\setup.exe","/S"],timeout=300); time.sleep(8); kill(); ok("new installer over 0.5.4b",bid()==NEW_BID,bid())
    m=go(P2); same("after installing over it",before,m.js(READ)); shot("4-over"); quit_(m); time.sleep(8); kill()
    uninst(); ok("uninstall again",not os.path.exists(EXE)); subprocess.run([new+r"\setup.exe","/S"],timeout=300); time.sleep(8); kill(); ok("new installer on a clean computer",bid()==NEW_BID,bid())
    m=go(r"C:\u3"); a=m.js(READ); ok("clean start runs the new build",isinstance(a,dict) and a["build"]==NEW_BID,a if not isinstance(a,dict) else a["build"]); rec("script errors, clean start",m.js(ERR)); shot("5-clean"); kill()
    rec("start menu",[p for b in (r"C:\ProgramData",os.environ["APPDATA"]) for p in glob.glob(b+r"\Microsoft\Windows\Start Menu\Programs\**\*olio*",recursive=True)])
ev=subprocess.run(["powershell","-c","Get-WinEvent -FilterHashtable @{LogName='Application';Level=2} -MaxEvents 15 -EA 0 | ?{$_.Message -match 'folio|updater'} | Format-List TimeCreated,Message | Out-String -Width 300"],capture_output=True,text=True).stdout.strip()
ok("no crashes in the Windows log",not ev,ev[-1500:] or "none")
