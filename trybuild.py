"""Does the Folio built on GitHub install, start, load pages and close cleanly? Files come from build.yml in built/."""
import glob, os, subprocess, time, hashlib
import wintest_lib as L
from wintest_lib import rec, shot
files = [f for f in glob.glob("built/**/*", recursive=True) if os.path.isfile(f)]
rec("files", [(os.path.basename(f), os.path.getsize(f) // 1048576, hashlib.sha256(open(f, "rb").read()).hexdigest()[:16]) for f in files])
exe = next(f for f in files if f.lower().endswith("installer.exe"))
t = time.time(); r = subprocess.run([os.path.abspath(exe), "/S"]); time.sleep(4)
rec("installer", f"exit {r.returncode}, {time.time() - t:.0f} s"); rec("installed", os.path.exists(L.EXE))
rec("ids", [l.strip() for l in open(os.path.join(os.path.dirname(L.EXE), "application.ini")) if l.startswith(("Version", "BuildID", "Vendor"))])
subprocess.run(["taskkill", "/F", "/IM", "folio.exe"], capture_output=True); time.sleep(2)
m = L.start(); time.sleep(6); shot("start")
rec("running", m.js(L.W + "return Services.appinfo.appBuildID+' '+Services.appinfo.name+' '+Services.appinfo.version+' sidebar='+!!w.document.getElementById('folio-sidebar')"))
OPEN = "const g=w.gBrowser,p=Services.scriptSecurityManager.getSystemPrincipal();g.selectedTab=g.addTab('%s',{triggeringPrincipal:p});for(let i=0;i<60;i++){await wait(500);if(!g.selectedTab.hasAttribute('busy')&&g.selectedBrowser.currentURI.spec!='about:blank')break}await wait(1500);return g.selectedTab.label+' | '+g.selectedBrowser.currentURI.spec+' | processes '+(await w.ChromeUtils.requestProcInfo()).children.length"
for n, u in (("wikipedia", "https://en.wikipedia.org/wiki/Web_browser"), ("github", "https://github.com/folio-browser/desktop"), ("settings", "about:folio")):
    rec(n, m.js(L.W + OPEN % u)); shot(n)
rec("crash reports", len(glob.glob(os.path.expandvars(r"%APPDATA%\**\Crash Reports\pending\*.dmp"), recursive=True)) + len(glob.glob(L.PROF + r"\minidumps\*.dmp")))
