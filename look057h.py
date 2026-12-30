# Full ad-block lists in a real Folio (part h). Ad hosts are pointed at this PC, so nothing outside is contacted: a blocked host errors, any other loads.
import json
NEW=["rdrclk.com","jayan-uvl.com","revbid.net","clickgenee.com","adosiz.net","dpuplet.net"]; BOTH=["doathair.com","ichlnk.com"]; FREE=["plain-one.test","plain-two.test"]
ALL=NEW+BOTH+FREE
P2="const P=Services.prefs;P.setStringPref('network.dns.localDomains','"+",".join(ALL)+"');P.setBoolPref('dom.security.https_only_mode',false);P.setBoolPref('dom.security.https_first',false);"
STATE="""const d=PathUtils.join(PathUtils.profileDir,'folio-blocker'),o={};for(const f of await IOUtils.getChildren(d)){const n=PathUtils.filename(f);if(/^ublock-(filters|privacy)\\.txt$/.test(n))o[n]=(await IOUtils.readUTF8(f)).split('\\n').length}let m={};try{m=await IOUtils.readJSON(PathUtils.join(d,'lists.json'))}catch(e){}o.pp=m.pp??null;o.mem=Math.round(Services.appinfo.processID&&(await ChromeUtils.requestProcInfo()).memory/1048576);return JSON.stringify(o)"""
def hosts(m):
    m.js("const t=gBrowser.addTab('http://localhost:8941/page',{triggeringPrincipal:Services.scriptSecurityManager.getSystemPrincipal()});gBrowser.selectedTab=t;await new Promise(r=>setTimeout(r,2500));return 1")
    h=m.js("const {NavigableManager:N}=ChromeUtils.importESModule('chrome://remote/content/shared/NavigableManager.sys.mjs');return N.getIdForBrowser(gBrowser.selectedBrowser)"); m.call("WebDriver:SwitchToWindow",{"handle":h})
    HITS.clear(); o=m.js("const o={at:location.href};for(const h of "+json.dumps(ALL)+")o[h]=await new Promise(r=>{const s=document.createElement('script');s.onload=()=>r('loaded');s.onerror=()=>r('blocked');s.src='http://'+h+':8941/a.js?'+Math.random();document.head.append(s);setTimeout(()=>r('nothing'),6000)});return o",True)
    if isinstance(o,dict): o["reached the server"]=sorted(set(HITS))
    return o
def judge(o):
    if not isinstance(o,dict): return "FAIL "+str(o)
    n=lambda l,v:sum(o.get(h)==v for h in l)
    good=n(NEW,"blocked")==len(NEW) and n(BOTH,"blocked")==len(BOTH) and n(FREE,"loaded")==len(FREE) and set(o["reached the server"])==set(FREE)
    return ("ok   " if good else "FAIL ")+f"full-list hosts blocked {n(NEW,'blocked')}/{len(NEW)}, old-list hosts {n(BOTH,'blocked')}/{len(BOTH)}, plain hosts loaded {n(FREE,'loaded')}/{len(FREE)} {o}"
def part_h():
    m=fresh("h1",P2); time.sleep(12); rec("new profile, lists",m.js(STATE)); rec("new profile, hosts",judge(hosts(m)))
    # a profile saved by an older Folio: first part of the list only, pp 1
    kill(); d=os.path.join(L.PROF,"folio-blocker")
    for f in ("ublock-filters.txt","ublock-privacy.txt"):
        p=os.path.join(d,f); t=open(p,encoding="utf8").read().splitlines()
        t=[x for x in t if not any(h in x for h in NEW)][:5000]; open(p,"w",encoding="utf8",newline="\n").write("\n".join(t))
    mp=os.path.join(d,"lists.json"); meta=json.load(open(mp,encoding="utf8")) if os.path.exists(mp) else {}
    meta["pp"]=1; json.dump(meta,open(mp,"w",encoding="utf8"))
    m=fresh("h1",P2); time.sleep(6); rec("old profile, lists",m.js(STATE)); time.sleep(6); rec("old profile, hosts",judge(hosts(m)))
