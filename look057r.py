"""Part r: what really lands on the clipboard for every way of copying a link (real Windows clipboard), and the install ring with motion on."""
import win32clipboard
class RQ(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        b = b'<!doctype html><title>Links</title><a href="http://127.0.0.1:8959/p/Readable-Name?id=7&utm_source=news&fbclid=abc" style="position:fixed;inset:0;background:#cde;font-size:40px">link</a>'
        s.send_response(200); s.send_header("Content-Type", "text/html"); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def log_message(s, *a): pass
def clip(set=None):
    for _ in range(20):
        try: win32clipboard.OpenClipboard(); break
        except Exception: time.sleep(.2)
    try:
        if set is not None: win32clipboard.EmptyClipboard(); win32clipboard.SetClipboardText(set, 13); return
        try: return win32clipboard.GetClipboardData(13)
        except Exception as e: return "NOTHING " + str(e)
    finally: win32clipboard.CloseClipboard()
def part_r():
    threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 8959), RQ).serve_forever, daemon=True).start()
    X = W + "const d=w.document,g=w.gBrowser,Z=wait,P=Services.prefs,pr=Services.scriptSecurityManager.getSystemPrincipal();"
    m = fresh("r1"); rec("r build", m.js("return Services.appinfo.appBuildID")); rec("r setting", m.js("return [Services.prefs.getBoolPref('folio.links.clean',null),Services.prefs.getBoolPref('privacy.query_stripping.strip_on_share.enabled',null)].join()"))
    m.js(X + 'g.selectedTab=g.addTab("http://127.0.0.1:8959/p/Readable-Name?id=7&utm_source=news&fbclid=abc",{triggeringPrincipal:pr});await Z(3000);return 1')
    def way(n, js=None, act=None):
        clip("EMPTY")
        try: r = m.js(X + js) if js else act()
        except Exception as e: r = "ERR " + str(e)[:200]
        time.sleep(1); rec("r " + n, [clip(), r])
    way("copy link command and shortcut", 'const c=d.getElementById("Folio:CopyURL"),k=[...d.querySelectorAll("key")].find(x=>x.getAttribute("command")==="Folio:CopyURL");c.doCommand();return k?[k.getAttribute("modifiers"),k.getAttribute("key")||k.getAttribute("keycode")].join(" "):"no key"')
    way("copy as markdown", 'd.getElementById("Folio:CopyURLMarkdown").doCommand();return 1')
    def bar():
        m.js(X + "w.focus();return 1");
        pyautogui.hotkey("ctrl", "l"); time.sleep(1.2); pyautogui.hotkey("ctrl", "c"); time.sleep(.5); v = m.js(X + "return [d.activeElement?.className||d.activeElement?.id,w.gURLBar.value].join(' | ')"); pyautogui.press("esc"); pyautogui.press("esc"); return v
    way("address bar, real Ctrl+L Ctrl+C", act=bar)
    way("sidebar tab menu, Copy link", 'const S=w.FolioSidebar,t=g.selectedTab;S.tabMenu(t,d.querySelector("#folio-sidebar .folio-side-tab"),200,200);await Z(600);const all=[...d.querySelectorAll(".folio-menu *")].filter(e=>!e.children.length&&e.textContent.trim()==="Copy link");const b=all[0]?.closest("button,[role=menuitem],.folio-menu-item")||all[0];if(!b)return "no item";b.click();return "clicked"')
    way("Share card, Copy link", 'w.FolioShare.open(g.selectedTab);await Z(1200);const c=d.getElementById("folio-share-card"),b=[...(c?.querySelectorAll("button")||[])].find(x=>x.textContent==="Copy link");if(!b)return "no button";b.click();return c.querySelector(".folio-share-url").textContent')
    def ctx(item):
        r = m.js(X + 'const b=g.selectedBrowser.getBoundingClientRect(),q=w.devicePixelRatio;w.focus();return [(w.mozInnerScreenX+b.x+b.width/2)*q,(w.mozInnerScreenY+b.y+b.height/2)*q]'); pyautogui.click(int(r[0]), int(r[1]), button="right"); time.sleep(1.5); shot("r-menu-" + item)
        v = m.js(X + 'const M=d.getElementById("contentAreaContextMenu"),f=i=>{const e=d.getElementById(i);return i+": "+(e.hidden?"hidden":w.getComputedStyle(e).display==="none"?"not shown":"shown")+(e.disabled?" greyed":"")+" \\""+e.label+"\\""};const o=[M.state,f("context-copylink"),f("context-stripOnShareLink")];const e=d.getElementById("%s");if(M.state==="open"&&!e.hidden)M.activateItem(e);return o' % item); time.sleep(.5); pyautogui.press("esc"); return v
    way("right click on a link, Copy Link", act=lambda: ctx("context-copylink"))
    way("right click on a link, the clean one", act=lambda: ctx("context-stripOnShareLink"))
    rec("r examples", m.js(X + 'await Z(3000);const L=["https://www.youtube.com/watch?v=dQw4w9WgXcQ&si=AbCd1234&t=42","https://youtu.be/dQw4w9WgXcQ?si=AbCd1234","https://www.instagram.com/reel/A1/?igsh=xyz","https://example.org/news?id=7&utm_source=x&utm_medium=social&fbclid=abc#part","https://www.amazon.com/Some-Long-Product-Name/dp/B000000000/ref=sr_1_3?keywords=lamp&sr=8-3&th=1","https://open.spotify.com/track/1?si=abc","https://x.com/a/status/1?s=20&t=abc"];const f=w.FolioActions.cleanURL;return f?L.map(u=>u+"  ->  "+f(u)):"this version has no clean links"'))
    if m.js("return Services.prefs.getBoolPref('folio.links.clean',null)") is not None:
        m.js('Services.prefs.setBoolPref("folio.links.clean",false);return 1'); way("copy link command with the setting off", 'd.getElementById("Folio:CopyURL").doCommand();return 1'); m.js('Services.prefs.clearUserPref("folio.links.clean");return 1')
        m.js('Services.prefs.setIntPref("ui.prefersReducedMotion",0);return 1')
        MODS = 'const c=g.selectedBrowser.contentDocument,cw=c.defaultView;const {FolioMods:M}=ChromeUtils.importESModule("resource:///modules/FolioMods.sys.mjs");const A=()=>c.querySelector(".mact");const st=()=>{const n=A(),[i,t]=n.children;return [n.className,i.className,Math.round(i.offsetWidth),"switch "+t.getAttribute("aria-checked"),"turning "+c.getAnimations({subtree:true}).filter(a=>a.animationName==="mring"&&a.playState==="running").length].join(" / ")};'
        run("r mods page", m, X + 'g.selectedTab=g.addTab("about:folio#mods",{triggeringPrincipal:pr});await Z(9000);' + MODS + 'return [cw.matchMedia("(prefers-reduced-motion: reduce)").matches,A()?st():"NO BUTTON"]')
        run("r ring", m, X + MODS + 'const og=M.get;w.__og=og;M.get=async function(i){await Z(4000);return og.call(this,i)};A().children[0].click();const o=[];for(const x of [150,900]){await Z(x);o.push(st())}return o'); shot("r-ring")
        run("r ring closes into the switch", m, X + MODS + 'const o=[];for(let i=0;i<24;i++){await Z(250);const s=st();if(o.at(-1)!==s)o.push(s)}M.get=w.__og;o.push(M.list().map(m=>m.id).join());return o'); shot("r-installed")
