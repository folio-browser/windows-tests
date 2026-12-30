"""Part x: how build 066f looks on real Windows: see-through glass over a dark and a bright desktop picture (dark and light mode), the mute button beside the close button in three layouts, the ring while a mod installs."""
import ctypes
from PIL import Image
X = W + "const d=w.document,g=w.gBrowser,Z=wait,P=Services.prefs,pr=Services.scriptSecurityManager.getSystemPrincipal();"
def paper(name, a, b):
    p = os.path.abspath("dl/" + name + ".bmp"); k = Image.linear_gradient("L").resize((1920, 1080))
    Image.merge("RGB", [k.point(lambda v, a=a[i], b=b[i]: int(a + (b - a) * v / 255)) for i in range(3)]).save(p)
    ok = ctypes.windll.user32.SystemParametersInfoW(20, 0, p, 3); time.sleep(2); return ok
MUTE = '''for(const [a,b] of [%s])P.setBoolPref(a,b);await Z(1500);const out=[],R=e=>e.getBoundingClientRect();
const rows=[...d.querySelectorAll("#folio-sidebar .folio-side-tab")].filter(r=>R(r).width>60).slice(0,3);if(rows.length<3)out.push("ONLY "+rows.length+" ROWS");
for(const [i,at] of ["soundplaying","muted","activemedia-blocked"].entries()){const r=rows[i];if(!r)continue;r.setAttribute(at,"true");await Z(200);const a=r.querySelector(".folio-side-tab-audio"),c=r.querySelector(".folio-side-tab-close"),t=r.querySelector(".folio-side-tab-title");InspectorUtils.addPseudoClassLock(r,":hover");await Z(350);
const A=R(a),C=R(c),T=R(t),hit=q=>d.elementFromPoint(q.x+q.width/2,q.y+q.height/2)?.closest("toolbarbutton")?.className;out.push([at,"speaker "+Math.round(A.x)+"-"+Math.round(A.right),"x "+Math.round(C.x)+"-"+Math.round(C.right),A.width>0&&A.right<=C.x?"ok":"OVERLAP",T.right<=A.x+.5?"ok":"TITLE UNDER","click speaker="+hit(A)+" x="+hit(C)].join(" | "))}
return out'''
CLEAN = 'for(const r of d.querySelectorAll("#folio-sidebar .folio-side-tab")){InspectorUtils.clearPseudoClassLocks(r);for(const a of ["soundplaying","muted","activemedia-blocked"])r.removeAttribute(a)}return 1'
MODS = 'const c=g.selectedBrowser.contentDocument,cw=c.defaultView;const {FolioMods:M}=ChromeUtils.importESModule("resource:///modules/FolioMods.sys.mjs");const A=()=>c.querySelector(".mact");const st=()=>{const n=A(),[i,t]=n.children;return [n.className,i.className,i.textContent,Math.round(i.offsetWidth),"switch "+t.getAttribute("aria-checked"),"busy "+i.getAttribute("aria-busy")].join(" / ")};'
def part_x():
    m = fresh("x1"); rec("x build", m.js("return Services.appinfo.appBuildID"))
    m.js(X + 'for(const t of ["Lecture notes","Release notes","Holiday plans"]){g.addTrustedTab("data:text/html,<title>"+t+"</title>");await Z(300)} g.selectedTab=g.addTrustedTab("about:newtab");await Z(1500);return 1')
    L3 = (("vertical", '["folio.island",false],["folio.toolbar.sidebar",true]'), ("toolbar on top", '["folio.island",false],["folio.toolbar.sidebar",false]'), ("island", '["folio.island",true],["folio.toolbar.sidebar",false]'))
    for n, p in L3:
        run("x mute and close, " + n, m, X + MUTE % p); shot("x-mute-" + n.replace(" ", "-")); m.js(X + CLEAN)
    m.js(X + 'P.setBoolPref("folio.island",false);P.setBoolPref("folio.toolbar.sidebar",true);P.setBoolPref("folio.seethrough",true);P.setIntPref("folio.seethrough.sidebar",15);P.setIntPref("folio.seethrough.page",15);await Z(3000);return 1')
    for wn, a, b in (("darkpic", (12, 16, 30), (60, 52, 80)), ("brightpic", (150, 190, 225), (250, 246, 250))):
        rec("x desktop picture " + wn, paper(wn, a, b))
        for light in (0, 1):
            run(f"x glass {wn} {'light' if light else 'dark'}", m, X + 'P.setIntPref("layout.css.prefers-color-scheme.content-override",%d);await Z(500);await w.FolioTheme?.apply?.();await Z(3000);const r=d.documentElement,t=d.querySelector("#folio-sidebar .folio-side-tab-title");return {active:P.getBoolPref("folio.seethrough.active",false),light:r.hasAttribute("folio-light"),paleGlass:r.hasAttribute("folio-pale-glass"),palePage:r.hasAttribute("folio-pale-page"),brightGlass:r.hasAttribute("folio-bright-glass"),side:r.style.getPropertyValue("--folio-st-sidebar"),card:r.style.getPropertyValue("--folio-st-card"),tabText:t&&w.getComputedStyle(t).color,shadow:t&&w.getComputedStyle(t).textShadow}' % light); shot(f"x-glass-{wn}-{'light' if light else 'dark'}")
    m = fresh("x2")
    run("x mods page", m, X + 'g.selectedTab=g.addTab("about:folio#mods",{triggeringPrincipal:pr});await Z(9000);' + MODS + 'return M.catalog?.mods.map(m=>m.meta.id).join()+" | "+(A()?st():"NO INSTALL BUTTON")')
    run("x slow install", m, X + MODS + 'const og=M.get;M.get=async function(i){await Z(2600);return og.call(this,i)};A().children[0].click();const o=[];for(const x of [150,1500]){await Z(x);o.push(st())}w.__og=og;return o'); shot("x-ring")
    run("x after install", m, X + MODS + 'await Z(4000);M.get=w.__og;const r=[st(),M.list().map(m=>m.id).join()];return r'); shot("x-installed")
    run("x removed again", m, X + MODS + 'await M.remove(A().dataset.act);await Z(900);return st()')
