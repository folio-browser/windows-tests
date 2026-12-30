"""Folio on real Windows: fresh profile, real mouse. Writes out/results.json + screenshots."""
import json, os, socket, subprocess, time, pyautogui, win32gui
EXE = r"C:\Program Files\Folio\folio.exe"; OUT = "out"; PROF = r"C:\fprof"; os.makedirs(OUT, exist_ok=True); os.makedirs(PROF, exist_ok=True)
R = {}
def rec(k, v): R[k] = v; print(k, "=", v, flush=True); json.dump(R, open(OUT + "/results.json", "w"), indent=1)
def shot(n): pyautogui.screenshot(OUT + f"/{n}.png")
class M:
    def __init__(s):
        for _ in range(60):
            try: s.s = socket.create_connection(("127.0.0.1", 2828), timeout=120); break
            except OSError: time.sleep(2)
        s.recv(); s.i = 1; s.call("WebDriver:NewSession", {"capabilities": {}}); s.call("WebDriver:SetTimeouts", {"script": 300000})
    def recv(s):
        b = b""
        while b":" not in b: b += s.s.recv(1)
        n, d = b.split(b":", 1); n = int(n)
        while len(d) < n: d += s.s.recv(n - len(d))
        return json.loads(d[:n])
    def call(s, name, p=None):
        b = json.dumps([0, s.i, name, p or {}]).encode(); s.s.sendall(str(len(b)).encode() + b":" + b); s.i += 1
        while True:
            r = s.recv()
            if r[0] == 1: return r
    def js(s, code, content=False):
        s.call("Marionette:SetContext", {"value": "content" if content else "chrome"})
        r = s.call("WebDriver:ExecuteAsyncScript", {"script": "const done=arguments[arguments.length-1];(async()=>{" + code + "})().then(v=>done(v===undefined?null:v),e=>done('ERR '+e))", "args": []})
        return (r[3] or {}).get("value") if r[3] else r[2]
W = "const w=Services.wm.getMostRecentWindow('navigator:browser'); const wait=ms=>new Promise(r=>setTimeout(r,ms));"

def start():
    open(PROF + r"\user.js", "w").write('user_pref("folio.welcome.completed", true);\nuser_pref("app.update.enabled", false);\nuser_pref("folio.updates.check", false);\n')
    subprocess.Popen([EXE, "-no-remote", "-profile", PROF, "--marionette", "--remote-allow-system-access"], env=dict(os.environ, MOZ_REMOTE_ALLOW_SYSTEM_ACCESS="1"))
    time.sleep(15); m = M(); time.sleep(5); return m
