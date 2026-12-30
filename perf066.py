"""The CPU/RAM work on pages, on real Windows (the Linux test is mods/tools/perftest.py). Own profiles, own test pages, no website is opened.
  perf066.py [w066d.tar] [ENGINES] [PARTS] [RELOADS]      example: perf066.py w066d.tar ed lfsmb 8
tar      the private build (differences on top of dl/New-Setup.mar, checked by sha256). Without it: the Folio that is already installed.
ENGINES  e = Folio's own page engine on, d = off (Dark Reader)
PARTS    l = first page after 3 fresh starts   f = small and hidden frames, light drawings   s = palette, see-through, off / on / off
         m = Settings > Mods and one mod (takes the mod list, so it may use the internet)    b = a dark page's own light button
Every line is "ok", "FAIL" or "not possible here" (this machine cannot do it, so nothing was proven). "info" lines are not judged.
"Light drawing" = a drawn frame in which the page's own style was still light. See-through is read from the page's styles, not from pixels."""
import base64, hashlib, http.server, io, json, os, shutil, socket, subprocess, sys, tarfile, threading, time, traceback
from PIL import Image
import wintest_lib as L
from wintest_lib import rec, shot
WIN = os.name == "nt"; A = sys.argv[1:]; TAR = []
while A and A[0].endswith(".tar"): TAR.append(A.pop(0))  # several: one after the other
ENGINES, PARTS, RELOADS = (A + ["ed", "lfsmb", "8"][len(A):])[:3]; RELOADS = int(RELOADS)

# ---------------------------------------------------------------- test pages
FRAME = """<!doctype html><style>body{background:#fff;color:#000}</style><body><p>Some text in a frame<script>
const log=window.log=[],lum=c=>{const v=(c.match(/[\\d.]+/g)||[0,0,0,0]).map(Number);return v[3]===0?-1:(v[0]+v[1]+v[2])/765};
const read=()=>{const b=getComputedStyle(document.body),h=document.documentElement;return{t:Math.round(performance.now()),w:innerWidth,h:innerHeight,l:lum(b.backgroundColor),vis:getComputedStyle(h).opacity==='0'?'clear':b.visibility,dr:h.hasAttribute('data-darkreader-scheme')}};
const ch=new MessageChannel;ch.port1.onmessage=()=>{log.push(read());requestAnimationFrame(go)};const go=()=>ch.port2.postMessage(0);requestAnimationFrame(go);
addEventListener('message',e=>{if(e.data==='state')e.source.postMessage({n:location.search.slice(1),now:read(),log},'*')});</script>"""
HOST = """<!doctype html><style>body{background:#fff}iframe{border:0}</style><body><script>
const S={normal:'width:300px;height:100px',one:'width:1px;height:1px',zero:'width:0;height:0',none:'display:none;width:300px;height:100px',flat:'width:300px;height:0',stay:'width:1px;height:1px'};
for(const site of['localhost','other.localhost'])for(const k in S){const f=document.createElement('iframe');f.style.cssText=S[k];f.id=k+(site==='localhost'?'':'-other');f.src='http://'+site+':'+location.port+'/frame?'+f.id;document.body.append(f)}
window.got={};addEventListener('message',e=>got[e.data.n]=e.data);window.ask=()=>{got={};document.querySelectorAll('iframe').forEach(f=>f.contentWindow.postMessage('state','*'))};
window.show=()=>document.querySelectorAll('iframe').forEach(f=>{if(!f.id.startsWith('stay'))f.style.cssText='width:300px;height:100px'})</script>"""
PAGE = """<!doctype html><title>p</title><style>body{background:#fff;color:#000}</style><body><p>Text <a href=/>link</a><script>window.starts=0;
new MutationObserver(l=>l.forEach(m=>{if(document.documentElement.hasAttribute('data-darkreader-scheme')&&m.oldValue===null)starts++})).observe(document.documentElement,{attributes:true,attributeOldValue:true,attributeFilter:['data-darkreader-scheme']})</script>"""
DARK = """<!doctype html><title>d</title><style>html,body{background:#111;color:#eee}html.light,html.light body{background:#fff;color:#000}</style><body><p style="height:900px">Text<script>
if(location.search==='?chatty')setInterval(()=>document.documentElement.style.setProperty('--x',Math.random()),30);let t=0;window.light=()=>{t=performance.now();document.documentElement.className='light';window.took=0;
const go=()=>{const v=getComputedStyle(document.body).backgroundColor.match(/\\d+/g).map(Number);if(performance.now()-t>60&&v[0]<120)took=performance.now()-t;else setTimeout(go,20)};go()}</script>"""
CLEARPAGE = "<!doctype html><style>:root{opacity:0!important;color-scheme:dark!important}:root,body{background:transparent!important}body{background:#fff}</style><body>x"
UNDER = "<!doctype html><style>html{color-scheme:dark}body{background:#c02040;margin:0}iframe{color-scheme:dark;border:0;width:400px;height:400px;display:block}</style><body><script>document.body.innerHTML='<iframe src=http://other.localhost:'+location.port+'/clear></iframe>'</script>"
PAGES = {"/frame": FRAME, "/host": HOST, "/dark": DARK, "/clear": CLEARPAGE, "/under": UNDER}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        b = PAGES.get(self.path.split("?")[0], PAGE).encode(); self.send_response(200); self.send_header("content-type", "text/html"); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)
class S6(http.server.ThreadingHTTPServer): address_family = socket.AF_INET6
def serve():
    """The same port on 127.0.0.1 and ::1: Windows tries ::1 for localhost too and waits seconds when nobody answers there."""
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
    try: s6 = S6(("::1", s.server_port), H); threading.Thread(target=s6.serve_forever, daemon=True).start()
    except OSError as e: rec("info ::1", str(e))
    return f"http://localhost:{s.server_port}"

# ---------------------------------------------------------------- results
TAG = ""; COUNT = dict(ok=0, FAIL=0, no=0); FAILS = []; NOT = []
def ok(what, good, info=""):
    k = "ok" if good else "FAIL"; COUNT[k] += 1; rec(f"{TAG} {what}", f"{k}   {info}")
    if not good: FAILS.append(f"{TAG} {what}")
def cannot(what, why): COUNT["no"] += 1; NOT.append(f"{TAG} {what}"); rec(f"{TAG} {what}", "not possible here: " + why)
def info(what, v): rec(f"{TAG} info {what}", v)

# ---------------------------------------------------------------- the build and its start
def kill():
    if WIN: subprocess.run(["taskkill", "/F", "/T", "/IM", "folio.exe"], capture_output=True)
    if Folio.proc: Folio.proc.kill(); Folio.proc.wait()
    Folio.proc = None; time.sleep(2)
def install():
    kill0 = lambda: (subprocess.run(["taskkill", "/F", "/IM", "folio.exe"], capture_output=True), time.sleep(2))
    kill0(); shutil.copyfile("dl/New-Setup.mar", "dl/shipped.exe"); subprocess.run([r"dl\shipped.exe", "/S"]); time.sleep(5); kill0()
    D = os.path.dirname(L.EXE); os.makedirs("dz", exist_ok=True); bad = []
    z = shutil.which("zstd") or r"C:\Program Files\Git\usr\bin\zstd.exe"
    for tar in TAR:
        shutil.rmtree('dz', ignore_errors=True); os.makedirs('dz')
        with tarfile.open("dl/" + tar) as t: t.extractall("dz", filter="data")
        for l in open("dz/SUMS"):
            h, f = l.split(); p = os.path.join(D, *f.split("/")); s = "dz/" + f.replace("/", "_") + ".zst"; os.makedirs(os.path.dirname(p), exist_ok=True)
            if os.path.exists(s):
                r = subprocess.run([z, "-d", "-f", "--long=28", "--memory=1024MB", "--patch-from=" + p, s, "-o", "dz/new"], capture_output=True, text=True)
                if r.returncode: bad.append(f + ": " + r.stderr[-200:]); continue
                shutil.copyfile("dz/new", p)
            else: shutil.copyfile("dz/" + f, p)
            if hashlib.sha256(open(p, "rb").read()).hexdigest() != h: bad.append(f + ": wrong sum")
    rec("patched", bad or "all files match")
    if bad: sys.exit(1)
WALL = os.path.abspath("perf-wall.png"); palette = lambda c: json.dumps({"accent": c, "sidebarBg": "#141820"})
def picture():
    g = Image.linear_gradient("L").resize((64, 64)); Image.merge("RGB", [g.point(lambda v, a=a: a + v * 32 // 255) for a in (0x20, 0x30, 0x40)]).save(WALL)

class Folio:
    """One Folio on its own new profile, wallpaper theme on from the first moment."""
    proc = None
    def __init__(s, name, engine):
        kill(); prof = os.path.join("C:\\" if WIN else os.environ["PERF_PROFILES"], "perf-" + name); shutil.rmtree(prof, ignore_errors=True); os.makedirs(prof)
        prefs = {"folio.welcome.completed": True, "folio.updates.check": False, "app.update.enabled": False, "app.update.auto": False, "browser.shell.checkDefaultBrowser": False,
                 "datareporting.policy.dataSubmissionPolicyBypassNotification": True, "remote.prefs.recommended": False, "browser.sessionstore.resume_from_crash": False, "ui.systemUsesDarkTheme": 1,
                 "widget.windows.window_occlusion_tracking.enabled": False,  # another window on top must not stop the drawing that is counted here
                 "network.dns.localDomains": "other.localhost", "folio.seethrough": False, "folio.pages.engine": engine, "folio.theme.wallpaper.path": WALL, "folio.theme.palette": palette("#88aaff")}
        with open(os.path.join(prof, "user.js"), "w", encoding="utf8") as f: f.writelines(f"user_pref({json.dumps(k)}, {json.dumps(v)});\n" for k, v in prefs.items())
        Folio.proc = subprocess.Popen([L.EXE, *([] if WIN else ["--headless"]), "-no-remote", "-profile", prof, "--marionette", "--remote-allow-system-access"], env=dict(os.environ, MOZ_REMOTE_ALLOW_SYSTEM_ACCESS="1"))
        s.m = L.M()
        for _ in range(40):
            if s.chrome("return !!Services.wm.getMostRecentWindow('navigator:browser')?.gBrowserInit?.delayedStartupFinished"): break
            time.sleep(.5)
        else: raise RuntimeError("the window did not get ready")
        time.sleep(5); s.first = s.call("WebDriver:GetWindowHandle")["value"]
        s.call("WebDriver:SetWindowRect", {"x": 0, "y": 0, "width": 1000 if not WIN else 1020, "height": 740}); time.sleep(.5)
    def call(s, c, a=None):
        r = s.m.call(c, a or {})
        if r[2]: raise RuntimeError(c + " " + str(r[2])[:500])
        return r[3]
    def js(s, code): return s.call("WebDriver:ExecuteScript", {"script": "const W=window.wrappedJSObject||window;" + code, "args": [], "sandbox": None})["value"]
    def chrome(s, code):
        s.call("Marionette:SetContext", {"value": "chrome"})
        try: return s.call("WebDriver:ExecuteScript", {"script": code, "args": [], "sandbox": "system"})["value"]
        finally: s.call("Marionette:SetContext", {"value": "content"})
    def mods(s, code): return s.chrome("const {FolioMods}=ChromeUtils.importESModule('resource:///modules/FolioMods.sys.mjs');" + code)
    def go(s, h): s.call("WebDriver:SwitchToWindow", {"handle": h, "focus": True})
    def nav(s, u): s.call("WebDriver:Navigate", {"url": u})
    def tab(s): h = s.call("WebDriver:NewWindow", {"type": "tab"})["handle"]; s.go(h); return h
    def pref(s, k, v): kind = "Bool" if isinstance(v, bool) else "String"; s.chrome(f"Services.prefs.set{kind}Pref({json.dumps(k)},{json.dumps(v)})")
    def pal(s, c): s.pref("folio.theme.palette", palette(c))

# ---------------------------------------------------------------- what a page looks like
BG = "const v=getComputedStyle(document.body).backgroundColor.match(/[\\d.]+/g).map(Number);return v[3]===0?-1:(v[0]+v[1]+v[2])/765"
CLEAR = "const c=e=>{const s=getComputedStyle(e),v=s.backgroundColor.match(/[\\d.]+/g).map(Number);return [s.backgroundColor,(v.length>3?v[3]:1)===0&&s.backgroundImage==='none']},t=getComputedStyle(document.body).color.match(/[\\d.]+/g).map(Number),h=c(document.documentElement),b=c(document.body);return {ok:h[1]&&b[1]&&(t[0]+t[1]+t[2])/765>.6,html:h[0],body:b[0],text:t.join()}"
SOLID = "const p=c=>{const v=c.match(/[\\d.]+/g).map(Number);return {a:v.length>3?v[3]:1,l:(v[0]+v[1]+v[2])/765}},g=e=>getComputedStyle(e).backgroundColor,h=g(document.documentElement),b=g(document.body),s=p(b).a===1?p(b):p(h),t=getComputedStyle(document.body).color;return {ok:s.a===1&&s.l<.4&&p(t).l>.6,html:h,body:b,text:t}"
COLOR = "return getComputedStyle(document.querySelector('a')).color"
def drawn(log): seen = [r for r in log if r["w"] >= 4 and r["h"] >= 4]; return [r for r in seen if r["l"] > .6 and r["vis"] == "visible"], seen
def tell(lit, seen): return f"{len(seen)} drawn, {len(lit)} light {[(r['t'], r['w'], r['h']) for r in lit[:3]]}"

# ---------------------------------------------------------------- parts
def first_load(name, engine):
    for i in range(3):
        f = Folio(f"{name}-l{i}", engine)
        if i == 0: info("build", f.chrome("return Services.appinfo.appBuildID+' '+Services.appinfo.version")); info("drawn by", f.chrome("return window.windowUtils.layerManagerType"))
        for what in ("first page after start", "second page"):
            f.nav(U + "/frame?" + what.split()[0]); time.sleep(2); lit, seen = drawn(json.loads(f.js("return JSON.stringify(W.log)"))); l = f.js(BG)
            if not seen: cannot(f"{what} {i + 1}", "nothing was drawn")
            else: ok(f"{what} {i + 1}: dark, never drawn light", l < .4 and not lit, f"{tell(lit, seen)}, brightness now {l:.2f}")
        if i == 0: shot(f"perf-{name}-first")

def frames(f, name):
    f.go(f.first); f.pref("folio.pages.disabledHosts", '["localhost","other.localhost"]'); f.nav(U + "/under"); time.sleep(1)
    im = Image.open(io.BytesIO(base64.b64decode(f.call("WebDriver:TakeScreenshot", {"full": False})["value"]))).convert("RGB"); f.pref("folio.pages.disabledHosts", "[]"); k = f.js("return devicePixelRatio")
    at = lambda x: im.getpixel((int(x * k), int(200 * k))) if x * k < im.width else None; a, b = at(200), at(500); ok("a waiting frame is really clear on screen", a and a == b, f"{a} {b}")
    state = lambda: (f.js("W.ask()"), time.sleep(.6), f.js("return JSON.parse(JSON.stringify(W.got))"))[2]
    f.nav(U + "/host"); time.sleep(3); l = f.js(BG); ok("the test page itself went dark", l < .4, l)
    s0 = state(); f.js("W.show()"); time.sleep(2); s1 = state(); ok("all 12 frames answered", len(s1) == 12, len(s1))
    for k in s1:
        before = s0.get(k, {}); b = before.get("now", {}); kind = k.split("-")[0]; now = s1[k]["now"]; lit, seen = drawn(s1[k]["log"][0 if kind == "normal" else len(before.get("log", [])):])
        if kind == "stay": ok(f"{k}: still tiny, nothing started, clear", now["vis"] == "clear" and not now["dr"], now); continue
        if kind in ("one", "zero", "none"): ok(f"{k}: waits while nobody can see it", b.get("vis") in ("clear", "") and not b.get("dr"), b)
        if kind == "normal": ok(f"{k}: dark", now["l"] < .4, tell(lit, seen)); continue
        if not seen: cannot(f"{k}: no light frame drawn", "nothing was drawn")
        else: ok(f"{k}: dark, no light frame drawn", now["l"] < .4 and not lit, tell(lit, seen))
    total = {}
    for _ in range(RELOADS):  # a flash that comes only sometimes
        f.nav(U + "/host"); time.sleep(1.8); s0 = state(); f.js("W.show()"); time.sleep(.8); s1 = state()
        for k in s1:
            if k.startswith("stay"): continue
            lit, seen = drawn(s1[k]["log"][0 if k.startswith("normal") else len(s0.get(k, {}).get("log", [])):]); t = total.setdefault(k, [0, 0, 0, 0]); t[0] += 1; t[1] += bool(lit); t[2] += len(lit); t[3] += len(seen)
    for k, (n, bad, lit, seen) in total.items():
        line = f"{bad} of {n} reloads had a light drawing ({lit} light of {seen} drawn)"
        if k.startswith("normal"): info(f"{k}, reloaded", line)  # known: 1 light drawing now and then (Linux: 2 of 16)
        elif not seen: cannot(f"{k}, reloaded", "nothing was drawn")
        else: ok(f"{k}, reloaded: never light", not bad, line)

def six(f, engine):
    tabs = []
    for i in range(6): tabs.append(f.tab()); f.nav(f"{U}/p?{i}")
    time.sleep(2)
    def each(code): return [(f.go(h), f.js(code))[1] for h in tabs]
    def step(what, fn, most, dark=True):
        each("W.starts=0"); fn(); time.sleep(1.5); s = each("return W.starts"); d = each(BG)
        ok(what, (engine or max(s) <= most) and all((x < .4) == dark for x in d), f"Dark Reader starts per tab {s}, pages {'dark' if max(d) < .4 else 'light' if min(d) > .6 else d}")
    d = each(BG); ok("6 pages are dark", max(d) < .4, d if max(d) >= .4 else ""); return tabs, each, step

def seethrough(f, name, engine):
    tabs, each, step = six(f, engine); worst = lambda r: next((x for x in r if not x["ok"]), r[0])
    def every(what, code): r = each(code); ok(what, all(x["ok"] for x in r), worst(r))
    def see(v): f.pref("folio.seethrough", v); time.sleep(2.5); return f.chrome("return Services.prefs.getBoolPref('folio.seethrough.active',false)")
    c0 = each(COLOR); step("palette change", lambda: f.pal("#ffaa66"), 1); c1 = each(COLOR); ok("every page has the new colors", all(x != y for x, y in zip(c0, c1)), f"{c0[0]} -> {c1[0]}")
    every("see-through off: solid dark, text light", SOLID); each("W.starts=0"); active = see(True)
    info("see-through on this machine", f.chrome("return JSON.stringify({active:Services.prefs.getBoolPref('folio.seethrough.active',false),windows:Services.sysinfo.getProperty('build',''),transparencyOff:window.matchMedia('(prefers-reduced-transparency: reduce)').matches})"))
    names = ["see-through on: open pages are really transparent, text light", "see-through on: a page loaded now is too", "palette changed under see-through: still transparent, text light", "see-through off again",
             "see-through off again: solid dark, text light", "see-through on again: transparent again", "and off again: solid dark, text light"]
    if active:
        info("Dark Reader starts when see-through goes on", each("return W.starts")); every(names[0], CLEAR); shot(f"perf-{name}-seethrough")
        f.go(tabs[0]); f.nav(f"{U}/p?fresh"); time.sleep(2); r = f.js(CLEAR); ok(names[1], r["ok"], r)
        f.pal("#88ffaa"); time.sleep(2.5); every(names[2], CLEAR)
        step(names[3], lambda: see(False), 1); every(names[4], SOLID)
        if see(True): every(names[5], CLEAR)
        else: ok(names[5], False, "it did not switch on a second time")
        left = see(False); every(names[6], SOLID); ok("the switch really went off", not left)
    else:
        for x in names: cannot(x, "Folio keeps see-through off on this machine")
        see(False)
    host = lambda v: lambda: f.pref("folio.pages.disabledHosts", v)
    step("this site switched off: pages get their own look", host('["localhost"]'), 0, False); step("and on again", host("[]"), 1)

def mods_part(f, name, engine):
    tabs, each, step = six(f, engine); page = f.tab()
    def opened(): f.go(page); f.nav("about:folio#mods"); time.sleep(4)
    step("Settings > Mods opened", opened, 0); f.go(page); shot(f"perf-{name}-mods")
    if not f.js("return !!document.querySelector('.mgrid .mact')?.children[0]"): return ok("a mod is installed", False, "no mod with a button on the page")
    f.js("document.querySelector('.mgrid .mact').children[0].click()"); mid = []
    for _ in range(20):
        time.sleep(1); mid = f.mods("return FolioMods.list().map(m=>m.id)")
        if mid: break
    ok("a mod is installed", len(mid) == 1, mid)
    if not mid: return
    q = json.dumps(mid[0]); time.sleep(1); on = lambda v: lambda: f.mods(f"FolioMods.setOn({q},{v})"); step("mod off", on("false"), 0); step("mod on", on("true"), 0)
    sl = f.mods("return FolioMods.list()[0].settings?.filter(s=>s.type==='number').map(s=>[s.id,s.min,s.max,s.step||1])[0]||null")
    if sl: step("its slider moved 10 steps", lambda: f.mods(f"for(let i=0;i<10;i++)FolioMods.setSetting({q},{json.dumps(sl[0])},Math.min({sl[2]},{sl[1]}+i*{sl[3]}))"), 0)
    else: info("slider", f"none in {mid[0]}")
    f.go(page); info("pictures kept while Mods is open", f.mods("return FolioMods._css?.size??null")); f.nav("about:blank"); time.sleep(1.5); n = f.mods("return FolioMods._css?.size??null"); ok("Settings closed: the Mods page's pictures are let go", n == 0, n)

def button(f):
    for q, most in (("", 700), ("?chatty", 2600)):
        f.tab(); f.nav(U + "/dark" + q); time.sleep(6); d = f.js(BG); f.js("W.light()"); time.sleep(3.2); t = f.js("return W.took")
        ok(f"dark page{q}: kept its own look, its light button is answered", d < .1 and 0 < t < most, f"{t:.0f} ms (limit {most}, measured on Linux)")

def part(what, fn):
    """A part that breaks is a FAIL of its own, the others still run."""
    try: fn()
    except (Exception, SystemExit) as e:
        traceback.print_exc(); ok(f"part '{what}' ran to its end", False, repr(e)[:400])
        try: shot(f"perf-error-{TAG}-{what}".replace(" ", "-"))
        except Exception: pass

if __name__ == "__main__":
    if TAR: install()
    if WIN:  # see-through needs Windows' own "Transparency effects"; this machine is thrown away afterwards
        import winreg
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k: winreg.SetValueEx(k, "EnableTransparency", 0, winreg.REG_DWORD, 1)
    picture(); U = serve(); t0 = time.time()
    try:
        for ch in ENGINES:
            engine = ch == "e"; name = "engine" if engine else "darkreader"; TAG = "[" + name + "]"
            if "l" in PARTS: part("first load", lambda: first_load(name, engine))
            for p, what, fn in (("f", "frames", lambda f: frames(f, name)), ("s", "see-through", lambda f: seethrough(f, name, engine)), ("m", "mods", lambda f: mods_part(f, name, engine)), ("b", "light button", button)):
                if p in PARTS: part(what, lambda: fn(Folio(f"{name}-{p}", engine)))
    finally: kill()
    TAG = ""; rec("TOTAL", f"{COUNT['ok']} ok, {COUNT['FAIL']} FAIL, {COUNT['no']} not possible here, {time.time() - t0:.0f} s"); rec("FAILED", FAILS or "none"); rec("NOT POSSIBLE HERE", NOT or "none"); sys.exit(bool(FAILS))
