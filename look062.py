"""066e on real Windows, new things only. Args: g = redirect guard, r = guard in a private window, w = password import, m = Mods page, menus, Downloads, light and dark."""
import sys
WHAT=sys.argv[1]; sys.argv[1]="z"
exec(open("look057.py",encoding="utf8").read())
PRE="const g=gBrowser,w=window,d=document,Z=ms=>new Promise(r=>setTimeout(r,ms));"
PRIV="const w=[...Services.wm.getEnumerator('navigator:browser')].find(x=>ChromeUtils.importESModule('resource://gre/modules/PrivateBrowsingUtils.sys.mjs').PrivateBrowsingUtils.isWindowPrivate(x)),g=w.gBrowser,d=w.document,Z=ms=>new Promise(r=>setTimeout(r,ms));"
rec("build",fresh("z0").js("return Services.appinfo.appBuildID"))
if "g" in WHAT or "r" in WHAT:
    m=fresh("zg"); TAG="private " if "r" in WHAT else ""
    if TAG: m.js("OpenBrowserWindow({private:true});await new Promise(r=>setTimeout(r,6000));return 1")
    js=lambda c: m.js((PRIV if TAG else PRE)+c)
    exec(open("look062guard.py",encoding="utf8").read()); shot("z-guard-"+(TAG.strip() or "normal"))
if "w" in WHAT:
    exec(open("look057p.py",encoding="utf8").read())
    FIND=W+"""const all=[];const walk=x=>{try{const z=x.document?.querySelector('migration-wizard');if(z)all.push(z);for(let i=0;i<x.frames.length;i++)walk(x.frames[i])}catch(e){}};for(const x of Services.wm.getEnumerator(null))walk(x);
for(const t of w.gBrowser.tabs){const b=t.linkedBrowser.browsingContext;for(const c of b?.getAllBrowsingContextsInSubtree?.()||[])if(c.window)walk(c.window)}const dl=w.gBrowser.getTabDialogBox(w.gBrowser.selectedBrowser).getContentDialogManager()._dialogs[0];if(dl?._frame?.contentWindow)walk(dl._frame.contentWindow);
const s=all[0]?.openOrClosedShadowRoot,view=()=>s?.querySelector('#wizard-deck')?.getAttribute('selected-view');if(!s)return 'no import window';"""
    csv=os.path.abspath("Test Passwords.csv"); open(csv,"w").write("name,url,username,password,note\n"+"".join(f"s{i},https://site{i}.example/login,user{i},open-sesame{i},\n" for i in range(3)))
    for kind in ("chrome","brave"):
        fake([1,1,1],kind); m=fresh("zw-"+kind)
        m.js(W+"const {MigrationUtils:U}=ChromeUtils.importESModule('moz-src:///browser/components/migration/MigrationUtils.sys.mjs');U.showMigrationWizard(w,{entrypoint:U.MIGRATION_ENTRYPOINTS.PASSWORDS,migratorKey:'"+kind+"'});await wait(6000);return 1"); shot(f"z-pw-{kind}-1")
        rec(kind+" picked",m.js(FIND+"return view()+' | '+s.querySelector('#migrator-name')?.textContent.trim()"))
        rec(kind+" after Import",m.js(FIND+"s.querySelector('#import').click();for(let i=0;i<40&&!/folio/.test(view());i++)await wait(300);await wait(500);s.querySelector('.folio-pw-copy')?.click();await wait(400);return view()+' | '+s.querySelector('div[name=\"page-folio-passwords\"]')?.innerText.replace(/\\s+/g,' ')")); shot(f"z-pw-{kind}-2")
        rec(kind+" clipboard",subprocess.run(["powershell","-c","Get-Clipboard"],capture_output=True,text=True).stdout.strip())
        m.js(FIND+"w.setTimeout(()=>s.querySelector('div[name=\"page-folio-passwords\"] .manual-password-import-select').click(),300);return 1"); time.sleep(5); shot(f"z-pw-{kind}-3")
        pyautogui.write(csv,interval=.02); pyautogui.press("enter"); time.sleep(6); shot(f"z-pw-{kind}-4")
        rec(kind+" logins",m.js(FIND+"const l=await Services.logins.getAllLogins();return (l.length==3?'ok   ':'FAIL ')+l.length+' logins '+l.map(x=>x.origin+' '+x.username).join()+' | '+view()"))
if "m" in WHAT:
    SH=PRE+"const P=Services.prefs,sp=Services.scriptSecurityManager.getSystemPrincipal(),go=async(u,ms=3500)=>{g.selectedTab=g.addTab(u,{triggeringPrincipal:sp});await Z(ms)};"
    for th,n in ((1,"dark"),(0,"light")):
        m=fresh("zm-"+n,f"Services.prefs.setIntPref('layout.css.prefers-color-scheme.content-override',{1-th});"); time.sleep(3)
        rec(n+" mods page",m.js(SH+"await go('about:folio#mods',9000);const t=g.selectedBrowser.contentDocument.body.innerText;return t.replace(/\\s+/g,' ').slice(0,500)")); shot(f"z-{n}-mods")
        m.js(SH+"P.setStringPref('folio.memory.counter','right');await go('about:folio#sync',3500);return 1"); shot(f"z-{n}-import"); m.js(SH+"await go('about:folio#look',3500);return 1"); shot(f"z-{n}-look")
        rec(n+" counter",m.js(PRE+"await Z(5000);return w.getComputedStyle(d.getElementById('folio-space-name'),'::after').content"))
        m.js(SH+"const p=d.getElementById('PanelUI-menu-button')||d.querySelector('#folio-side-menu');p?.click();await Z(1500);return 1"); shot(f"z-{n}-menu"); pyautogui.press("esc"); time.sleep(1)
        rec(n+" bottom of the window",m.js(PRE+"const b=g.selectedBrowser.getBoundingClientRect(),o=[];for(let y=w.innerHeight-1;y>w.innerHeight-24;y-=4){const e=d.elementFromPoint(w.innerWidth/2,y);o.push(y+':'+(e?.id||e?.localName))}return 'page ends '+b.bottom+' of '+w.innerHeight+' | '+o.join(' ')"))
        rec(n+" errors",m.js("return Services.console.getMessageArray().map(x=>String(x.message||x)).filter(x=>/folio/i.test(x)&&/JavaScript Error/.test(x)).slice(-6).join(' ## ')||'none'"))
