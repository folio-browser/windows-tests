"""Part i: does Windows' frosted glass follow Folio's light/dark look when the window itself says which one it is? PC set to light, then to dark."""
import winreg, ctypes
from PIL import Image
INK = 'const S=e=>{const c=w.getComputedStyle(e);return [c.color,c.backgroundColor,c.colorScheme].join(" / ")};'
MENUS = (("tabmenu", INK + 'const t=g.selectedTab;w.FolioSidebar.tabMenu(t,d.querySelector("#folio-sidebar .folio-side-tab"),200,200);await Z(900);const e=d.querySelector(".folio-menu");return e?S(e):"no menu"'),
  ("pagemenu", INK + 'const e=d.getElementById("toolbar-context-menu");e.openPopupAtScreen(w.mozInnerScreenX+400,w.mozInnerScreenY+200,true);await Z(900);return [e.state,S(e),S([...e.children].find(x=>!x.hidden&&x.localName=="menuitem")||e)]'),
  ("addressbar", INK + 'w.gURLBar.focus();w.gURLBar.search("exam");await Z(1500);return [S(w.gURLBar.inputField),w.gURLBar.view.isOpen]'))
def part_i():
    X = W + "const d=w.document,g=w.gBrowser,Z=wait,P=Services.prefs;"
    def pc(light):
        k = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        for n in ("AppsUseLightTheme", "SystemUsesLightTheme"): winreg.SetValueEx(k, n, 0, winreg.REG_DWORD, light)
        ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x1A, 0, "ImmersiveColorSet", 2, 3000, None); time.sleep(3)
    for pl in (1, 0):
        pc(pl); m = fresh("i%d" % pl)
        m.js(X + 'for(const t of ["Lecture notes","Release notes"]){g.addTrustedTab("data:text/html,<title>"+t+"</title>");await Z(300)} g.selectedTab=g.addTrustedTab("about:newtab");P.setBoolPref("folio.seethrough",true);await Z(3500);return 1')
        for fl in (0, 1):
            for fix in ("",):
                n = f"i-pc{'light' if pl else 'dark'}-folio{'light' if fl else 'dark'}-{'fix' if fix else 'now'}"
                r = m.js(X + 'P.setIntPref("layout.css.prefers-color-scheme.content-override",%d);await Z(3500);const t=d.querySelector("#folio-sidebar .folio-side-tab-title");return [P.getBoolPref("folio.seethrough.active",false),w.getComputedStyle(d.documentElement).colorScheme,d.documentElement.hasAttribute("folio-pale-glass"),t&&w.getComputedStyle(t).color]' % fl)
                shot(n); im = Image.open(OUT + f"/{n}.png").convert("RGB"); rec(n, [r, "glass sidebar", im.getpixel((120, 480)), "page", im.getpixel((900, 150))])
                for what, js in MENUS:
                    run(n + " " + what, m, X + js); shot(n + "-" + what); m.js(X + 'for(const p of d.querySelectorAll("menupopup,panel"))try{p.hidePopup()}catch(e){};w.gURLBar.view.close();w.gURLBar.blur();await Z(500);return 1')
        m.js(X + 'P.setBoolPref("folio.seethrough",false);await Z(1500);return 1'); rec(f"i-pc{pl} glass off again", m.js(X + 'return [d.documentElement.style.colorScheme,w.getComputedStyle(d.documentElement).colorScheme]')); m.js(X + 'P.clearUserPref("layout.css.prefers-color-scheme.content-override");return 1')
    pc(1)
