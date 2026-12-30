# Redirect guard on real Windows (same cases as the Linux test). js() and TAG come from look062.py.
AD="http://07c225f3.online:P/ad"; AFF="http://click.linksynergy.com:P/deeplink"; SHOP="http://shop.test:P/item"; LOGIN="http://login.test:P/oauth"
class GH(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_GET(s):
        P=str(s.server.server_port); q=s.path
        if q.startswith("/hop"):
            s.send_response(302); s.send_header("Location",{"a":AD,"s":SHOP}[q[-1]].replace("P/",P+"/",1)); s.end_headers(); return
        U={"ad":AD,"aff":AFF,"shop":SHOP,"login":LOGIN,"hopad":"http://mid.test:P/hop?a","hopshop":"http://mid.test:P/hop?s"}
        body="<title>"+s.headers["Host"].split(":")[0]+"</title><body style='margin:0'>"
        m=re.match(r"/(open|openno|win|link|blank|timer|under)-(\w+)",q)
        if m:
            k,u=m[1],U[m[2]].replace(":P",":"+P)
            big="style='display:block;width:100vw;height:100vh;background:#cde'"
            body+={"open":f"<div {big} onclick=\"window.open('{u}')\">x</div>","openno":f"<div {big} onclick=\"window.open('{u}','_blank','noopener')\">x</div>",
             "win":f"<div {big} onclick=\"window.open('{u}','w','width=500,height=400')\">x</div>",
             "link":f"<a {big} href='{u}'>x</a>","blank":f"<a {big} target=_blank href='{u}'>x</a>",
             "timer":f"<script>setTimeout(()=>location='{u}',500)</script>",
             "under":f"<div {big} onclick=\"window.open('{U['shop'].replace(':P',':'+P)}');setTimeout(()=>location='{u}',300)\">x</div>"}[k]
        s.send_response(200); s.send_header("Content-Type","text/html"); s.send_header("Cache-Control","no-store"); s.end_headers(); s.wfile.write(body.encode())
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),GH); P=srv.server_port; threading.Thread(target=srv.serve_forever,daemon=True).start()
rec("guard ready",js('''Services.prefs.setBoolPref("dom.security.https_first",false);Services.prefs.setBoolPref("dom.security.https_only_mode",false);Services.prefs.setBoolPref("dom.security.https_first_schemeless",false);
Services.prefs.setStringPref("network.dns.localDomains","news.test,shop.test,login.test,mid.test,07c225f3.online,click.linksynergy.com");
const {FolioRedirectGuard:G}=ChromeUtils.importESModule("resource:///modules/FolioRedirectGuard.sys.mjs");for(let i=0;i<40&&!G.rules;i++)await Z(250);return G.level+" rules="+(G.rules&&G.rules.size)'''))
def grun(level,page,want,anyway=False):
    r=js(f'''const {{FolioRedirectGuard:G}}=ChromeUtils.importESModule("resource:///modules/FolioRedirectGuard.sys.mjs");
Services.prefs.setStringPref("folio.redirectGuard.level",{json.dumps(level)});w.FolioToast.hide(true);
const wins=()=>[...Services.wm.getEnumerator("navigator:browser")];const keep=g.selectedTab,n0=G.stopped;
const t=g.selectedTab=g.addTrustedTab("http://news.test:{P}/{page}");await Z(450);const before=new Set(wins().flatMap(x=>[...x.gBrowser.tabs]));
if(!{json.dumps(page)}.startsWith("timer")){{const b=t.linkedBrowser.getBoundingClientRect();for(const e of["mousemove","mousedown","mouseup"])w.synthesizeMouseEvent(e,b.x+b.width/2,b.y+b.height/2,{{button:0,clickCount:e=="mousemove"?0:1}},{{isDOMEventSynthesized:false,isWidgetEventSynthesized:false}});}}
await Z(1300);const host=x=>{{try{{return x.linkedBrowser.currentURI.host||"blank"}}catch(e){{return "blank"}}}};
let extra=()=>wins().flatMap(x=>[...x.gBrowser.tabs]).filter(x=>!before.has(x));
let out="stopped="+(G.stopped-n0)+" here="+host(t)+" new=["+extra().map(host)+"] msg="+(d.getElementById("folio-notice")?.textContent||"-");
if({json.dumps(anyway)}){{d.querySelector("#folio-notice .folio-notice-btn")?.click();await Z(1000);out+=" | after Open anyway: here="+host(t)+" new=["+extra().map(host)+"]"}}
for(const x of extra()){{const o=x.ownerDocument?.defaultView;if(!o)continue;o!==w?o.close():g.removeTab(x)}};g.selectedTab=keep;if(t.isConnected)g.removeTab(t);return out''')
    ok="stopped=" in r and ("stopped=1" in r)==want; HO={"ad":"07c225f3.online","hopad":"07c225f3.online","aff":"click.linksynergy.com","shop":"shop.test","hopshop":"shop.test","login":"login.test"}[page.split("-")[1]]
    ok=ok and (HO in r.split("msg=")[0])!=want and (not anyway or HO in r.split("anyway:")[-1]); rec(f"guard {TAG}{level} {page}",("ok   " if ok else "FAIL ")+str(r)); return ok
GR=[grun("balanced","open-ad",True,True),grun("balanced","win-ad",True),grun("balanced","timer-ad",True,True),grun("balanced","open-hopad",True),
 grun("balanced","open-login",False),grun("balanced","win-login",False),grun("balanced","open-shop",False),grun("balanced","open-aff",False),grun("balanced","timer-shop",False),grun("balanced","timer-aff",False),
 grun("balanced","link-ad",False),grun("balanced","blank-ad",False),grun("balanced","link-hopshop",False),
 grun("strict","link-ad",True),grun("strict","blank-ad",True),grun("strict","link-hopad",True),grun("strict","link-aff",True),grun("strict","link-shop",False),grun("strict","link-hopshop",False),grun("strict","open-login",False),
 grun("off","open-ad",False)]
rec(f"guard {TAG}total",("PASS " if all(GR) else "FAIL ")+f"{sum(GR)} of {len(GR)}")
