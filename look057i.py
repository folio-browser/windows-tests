"""Part i: does Windows' frosted glass follow Folio's light/dark look when the window itself says which one it is? PC set to light, then to dark."""
import winreg, ctypes
from PIL import Image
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
            for fix in ("", "dark" if not fl else "light"):
                n = f"i-pc{'light' if pl else 'dark'}-folio{'light' if fl else 'dark'}-{'fix' if fix else 'now'}"
                r = m.js(X + 'P.setIntPref("layout.css.prefers-color-scheme.content-override",%d);d.documentElement.style.colorScheme="%s";await Z(3500);const t=d.querySelector("#folio-sidebar .folio-side-tab-title");return [P.getBoolPref("folio.seethrough.active",false),w.getComputedStyle(d.documentElement).colorScheme,d.documentElement.hasAttribute("folio-pale-glass"),t&&w.getComputedStyle(t).color]' % (fl, fix))
                shot(n); im = Image.open(OUT + f"/{n}.png").convert("RGB"); rec(n, [r, "glass sidebar", im.getpixel((120, 480)), "page", im.getpixel((900, 150))])
        m.js(X + 'd.documentElement.style.colorScheme="";P.clearUserPref("layout.css.prefers-color-scheme.content-override");return 1')
    pc(1)
