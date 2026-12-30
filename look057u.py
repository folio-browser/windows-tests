"""Part u: Ctrl+C on the whole address in the address bar copies the clean link; a part, typed text, Cut and the switched-off setting stay as they are."""
exec(open("look057r.py", encoding="utf8").read())
def part_u():
    threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 8959), RQ).serve_forever, daemon=True).start()
    X = W + "const d=w.document,g=w.gBrowser,Z=wait,pr=Services.scriptSecurityManager.getSystemPrincipal();"
    m = fresh("u1"); rec("u build", m.js("return Services.appinfo.appBuildID"))
    def go(u): m.js(X + 'g.selectedTab=g.addTab(' + json.dumps(u) + ',{triggeringPrincipal:pr});await Z(2500);w.focus();return 1')
    def way(n, *keys, typed=None):
        clip("EMPTY"); m.js(X + "w.focus();return 1"); pyautogui.hotkey("ctrl", "l"); time.sleep(1)
        if typed: pyautogui.write(typed, interval=.02); time.sleep(.5)
        for k in keys: pyautogui.hotkey(*k); time.sleep(.4)
        v = m.js(X + "const u=w.gURLBar;return [u.focused,u.value,u.selectionStart,u.selectionEnd,'typed '+u.valueIsTyped].join(' | ')")
        rec("u " + n, [clip(), v]); pyautogui.press("esc"); pyautogui.press("esc"); time.sleep(.3)
    U = "http://127.0.0.1:8959/p/Readable-Name?id=7&utm_source=news&utm_medium=social#part"; C = ("ctrl", "c")
    go(U);
    way("whole address", C); way("whole address, second time", C)
    way("only the start of it", ("home",), *[("shift", "right")] * 24, C)
    way("cut", ("ctrl", "x"))
    way("typed by hand", ("ctrl", "a"), C, typed="http://127.0.0.1:8959/x?utm_source=me")
    way("typed words", ("ctrl", "a"), C, typed="two words")
    m.js('Services.prefs.setBoolPref("folio.links.clean",false);return 1'); way("setting off", C); m.js('Services.prefs.clearUserPref("folio.links.clean");return 1')
    go("http://127.0.0.1:8959/p/caf%C3%A9%20x?id=7&q=a%26b"); way("nothing to clean", C)
    go("http://127.0.0.1:8959/p/caf%C3%A9%20x?q=a%26b&utm_source=n"); way("special letters", C)
    go("about:folio"); way("Folio settings page", C)
    kill()
