"""RAM and CPU of several browsers with the same public pages, on real Windows. One run = one round.
  mem059.py ORDER      ORDER = letters: f Folio candidate, p Folio public 0.5.4b, x Firefox, c Chrome, e Edge, g Gunwale
Every browser: fresh profile, own first-run screens off where possible, the same pages opened one by one from the command line.
Counts EVERY process the browser started (Gunwale's engine is msedgewebview2.exe, a child of it).
  ram_MB      = private working set (RAM only this browser uses)       commit_MB = private bytes (RAM + what was pushed to the page file)
  cpu_s       = processor seconds used by all its processes during the 30 s window
Handing RAM back to Windows lowers ram_MB but not commit_MB, so always read both."""
import subprocess, sys, os, time, shutil, tarfile, hashlib, urllib.request
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "psutil"], check=True)
import psutil, win32gui, win32con, win32process
import wintest_lib as L
from wintest_lib import rec, shot

ORDER = sys.argv[1] if len(sys.argv) > 1 else "fpxceg"
PAGES = ["https://en.wikipedia.org/wiki/Web_browser", "https://github.com/trending", "https://www.bbc.com/news", "https://www.theverge.com/",
         "https://developer.mozilla.org/en-US/docs/Web/HTML", "https://www.nasa.gov/", "https://arstechnica.com/", "https://www.theguardian.com/international"]
FOLIO = os.path.dirname(L.EXE)
PF, PF86 = os.environ["ProgramFiles"], os.environ["ProgramFiles(x86)"]
first = lambda *c: next((p for p in c if os.path.exists(p)), None)

def folio_install():
    shutil.copyfile("dl/New-Setup.mar", "dl/shipped.exe"); subprocess.run([r"dl\shipped.exe", "/S"]); time.sleep(5)
    subprocess.run(["taskkill", "/F", "/IM", "folio.exe"], capture_output=True)
    shutil.copytree(FOLIO, r"C:\folio-public"); cand = r"C:\folio-new"; shutil.copytree(FOLIO, cand)
    os.makedirs("dz", exist_ok=True); tarfile.open("dl/w059a.tar").extractall("dz", filter="data"); bad = []
    z = shutil.which("zstd") or r"C:\Program Files\Git\usr\bin\zstd.exe"
    for l in open("dz/SUMS"):
        h, f = l.split(); p = os.path.join(cand, *f.split("/")); s = "dz/" + f.replace("/", "_") + ".zst"
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if os.path.exists(s): subprocess.run([z, "-d", "-f", "--long=28", "--memory=1024MB", "--patch-from=" + p, s, "-o", "dz/new"], capture_output=True); shutil.copyfile("dz/new", p)
        else: shutil.copyfile("dz/" + f, p)
        if hashlib.sha256(open(p, "rb").read()).hexdigest() != h: bad.append(f)
    rec("candidate files", bad or "all match"); assert not bad

def gecko(exe, folio):
    def go(prof):
        os.makedirs(prof, exist_ok=True)
        u = 'user_pref("browser.shell.checkDefaultBrowser", false);\nuser_pref("app.update.enabled", false);\nuser_pref("datareporting.policy.dataSubmissionPolicyBypassNotification", true);\n'
        if folio: u += 'user_pref("folio.welcome.completed", true);\nuser_pref("folio.updates.check", false);\n'
        else: u += 'user_pref("browser.aboutwelcome.enabled", false);\nuser_pref("termsofuse.bypassNotification", true);\n'
        open(prof + r"\user.js", "w").write(u); return [exe, "-profile", prof]
    return go
chromium = lambda exe: lambda prof: [exe, "--user-data-dir=" + prof, "--no-first-run", "--no-default-browser-check"]

def gunwale():
    p = os.path.abspath("gunwale.exe")
    urllib.request.urlretrieve("https://github.com/Hansolox80/gunwale/releases/download/v1.0.0-beta.8/gunwale-v1.0.0-beta.8-windows-x64.exe", p)
    return p

WEBVIEW_BEFORE = set()
def webviews(): return {p.info["pid"] for p in psutil.process_iter(["pid", "name"]) if (p.info["name"] or "").lower() == "msedgewebview2.exe"}
def tree(root, seen):
    """The browser's processes: the first one, everything below it, and any with the same program file."""
    for p in psutil.process_iter(["pid", "ppid", "exe", "create_time"]):
        i = p.info
        if i["pid"] in seen: continue
        if i["ppid"] in seen or (i["exe"] and root and i["exe"].lower() == root.lower()): seen[i["pid"]] = p
        # Gunwale's engine is started outside its own process tree: take the WebView2 processes that were not there before
        elif root and root.lower().endswith("gunwale.exe") and (i["exe"] or "").lower().endswith("msedgewebview2.exe") and i["pid"] not in WEBVIEW_BEFORE: seen[i["pid"]] = p
    return [p for p in seen.values() if p.is_running()]

def sample(root, seen):
    for _ in range(3): ps = tree(root, seen)
    ram = com = ws = cpu = n = 0; names = {}
    for p in ps:
        try: m = p.memory_full_info(); c = p.cpu_times(); nm = p.name()
        except psutil.Error: continue
        ram += m.uss; com += m.private; ws += m.rss; cpu += c.user + c.system; n += 1; names[nm] = names.get(nm, 0) + 1
    return dict(processes=n, names=names, ram_MB=round(ram / 2**20), commit_MB=round(com / 2**20), working_set_sum_MB=round(ws / 2**20)), cpu

def windows(pids):
    out = []
    def cb(h, _):
        if win32gui.IsWindowVisible(h) and win32gui.GetWindowText(h) and win32process.GetWindowThreadProcessId(h)[1] in pids: out.append(h)
    win32gui.EnumWindows(cb, None); return out

def timed(root, seen, secs=30):
    a, c0 = sample(root, seen); time.sleep(secs); b, c1 = sample(root, seen); b["cpu_s"] = round(c1 - c0, 2); return b

def measure(name, exe, args):
    seen = {}; base = args("C:\\m-" + name)
    WEBVIEW_BEFORE.clear(); WEBVIEW_BEFORE.update(webviews())
    p = subprocess.Popen(base); seen[p.pid] = psutil.Process(p.pid); time.sleep(12)
    r = dict(empty=timed(exe, seen, 10))
    for u in PAGES: subprocess.Popen(base + [u]); time.sleep(6); tree(exe, seen)
    time.sleep(15); shot(name + "-loaded"); r["8 pages, just loaded"] = timed(exe, seen)
    time.sleep(90); r["8 pages, 2 min later"] = timed(exe, seen)
    hs = windows(set(seen)); r["window titles"] = [win32gui.GetWindowText(h)[:80] for h in hs]
    for h in hs: win32gui.ShowWindow(h, win32con.SW_MINIMIZE)
    time.sleep(20); r["minimized"] = timed(exe, seen)
    r["engine_processes_already_running_not_counted"] = len(WEBVIEW_BEFORE); rec(name, r)
    for q in tree(exe, seen):
        try: q.kill()
        except psutil.Error: pass
    time.sleep(8)

B = {}
if set("fp") & set(ORDER):
    folio_install(); B["f"] = ("folio-059a", r"C:\folio-new\folio.exe", True); B["p"] = ("folio-0.5.4b", r"C:\folio-public\folio.exe", True)
v = psutil.virtual_memory(); rec("pc", dict(ram_GB=round(v.total / 2**30, 1), cores=psutil.cpu_count())); rec("order", ORDER)
for ch in ORDER:
    try:
        if ch in B: n, exe, _ = B[ch]; measure(n, exe, gecko(exe, True))
        elif ch == "x": exe = first(PF + r"\Mozilla Firefox\firefox.exe"); rec("firefox exe", exe); measure("firefox", exe, gecko(exe, False))
        elif ch == "c": exe = first(PF + r"\Google\Chrome\Application\chrome.exe", PF86 + r"\Google\Chrome\Application\chrome.exe"); measure("chrome", exe, chromium(exe))
        elif ch == "e": exe = first(PF86 + r"\Microsoft\Edge\Application\msedge.exe", PF + r"\Microsoft\Edge\Application\msedge.exe"); measure("edge", exe, chromium(exe))
        elif ch == "g": exe = gunwale(); measure("gunwale", exe, lambda prof: [exe])
    except Exception as e: rec("ERROR " + ch, repr(e)[:400]); shot("error-" + ch)
