# Part z: sleeping tabs. Typed text that must keep a tab awake, the free memory reading behind "sleep sooner when memory is low", and how long real sites take to wake.
subprocess.run([sys.executable,"-m","pip","install","-q","psutil"],check=True)
import psutil
QHTML='<!doctype html><title>q</title><body><input id=pw type=password><div id=h></div><iframe id=blank></iframe><iframe id=src srcdoc="<body contenteditable>old</body>"></iframe><div id=c contenteditable>old</div>\n<script>const r=h.attachShadow({mode:"open"}); r.innerHTML="<textarea></textarea>"; const bd=blank.contentDocument; bd.open(); bd.write("<body>old</body>"); bd.close(); bd.designMode="on";\nif(location.search=="?fake") setTimeout(()=>{c.textContent="faked"; c.dispatchEvent(new InputEvent("input",{bubbles:true,composed:true}))},800);\nsetInterval(()=>{document.title=JSON.stringify([pw.value,r.firstChild.value,bd.body.textContent.trim(),src.contentDocument?.body?.textContent.trim(),c.textContent])},200)</script>'
class Q(http.server.BaseHTTPRequestHandler):
    def do_GET(s): b=QHTML.encode(); s.send_response(200); s.send_header("Content-Type","text/html"); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
    def log_message(s,*a): pass
GZ=W+"const g=w.gBrowser,Z=wait;"
TEXT=r"""
const sp=Services.scriptSecurityManager.getSystemPrincipal(), T=w.FolioTabs, out={};
const t0=g.selectedTab, U="http://localhost:8914/q.html", open=async q=>{const t=g.addTab(U+q,{triggeringPrincipal:sp}); g.selectedTab=t; await Z(1800); return t};
const fr=(id)=>`{const f=content.document.getElementById("${id}"),W=f.contentWindow;W.focus();W.document.body.focus();W.getSelection().collapse(W.document.body.firstChild,3)}`;
const FOC={blank:fr("blank"),src:fr("src"),c:`content.document.getElementById("c").focus();content.getSelection().collapse(content.document.getElementById("c").firstChild,3)`,shadow:`content.document.getElementById("h").openOrClosedShadowRoot.firstChild.focus()`,pw:`content.document.getElementById("pw").focus()`,fill:`content.document.getElementById("pw").setUserInput("saved")`};
const type=async(t,id,s)=>{const bc=t.linkedBrowser.browsingContext; t.linkedBrowser.focus(); t.linkedBrowser.messageManager.loadFrameScript("data:,"+encodeURIComponent(FOC[id]),false); await Z(300); const u=w.windowUtils; for(const c of s){ const e=new w.KeyboardEvent("keydown",{key:c}); const tip=Cc["@mozilla.org/text-input-processor;1"].createInstance(Ci.nsITextInputProcessor); tip.beginInputTransaction(w,()=>{}); const k=new w.KeyboardEvent("",{key:c,keyCode:c==="\b"?8:0}); tip.keydown(k); tip.keyup(k); await Z(30);} await Z(300)};
const tabs={}; for(const k of ["none","fake","fill","blank","src","shadow","pw","c"]){ const t=tabs[k]=await open("?"+k); if(k!=="none"&&k!=="fake") await type(t,k,k==="fill"?"":"hey"); out[k]=[t.label]; }
g.selectedTab=t0; await Z(1500); for(const k in tabs) out[k].push(T.hasUnsavedText(tabs[k]));
const n=T.hibernateOthers(t0); await Z(500); out.others=n; for(const k in tabs) out[k].push(T.isHibernated(tabs[k])?"asleep":"awake");
const nw=g.replaceTabWithWindow(tabs.c); await new Promise(r=>nw.addEventListener("load",r,{once:true})); await Z(5000);
const mt=nw.gBrowser.tabs.find(t=>t.linkedBrowser.currentURI.spec.endsWith("?c")); out.moved=[!!mt, mt?.label, mt&&nw.FolioTabs?.hasUnsavedText(mt)]; nw.close();
return JSON.stringify(out);"""
LOW=r"""const T=w.FolioTabs,sp=Services.scriptSecurityManager.getSystemPrincipal(),P=Services.prefs,t0=g.selectedTab,ts=[];
for(let i=0;i<6;i++){const t=g.addTab("http://localhost:8914/?n"+i,{triggeringPrincipal:sp});ts.push(t);g.selectedTab=t;await Z(900)} g.selectedTab=t0;await Z(800);
const out={freePercent:await T.freePercent()};ts.forEach((t,i)=>t.updateLastAccessed(Date.now()-(20-i)*60000));
out.off=await T.sweepLowMemory();P.setBoolPref("folio.hibernate.lowMemory",true);P.setIntPref("folio.hibernate.lowMemory.percent",1);out.plenty=await T.sweepLowMemory();
P.setIntPref("folio.hibernate.lowMemory.percent",101);out.low=await T.sweepLowMemory();out.asleep=ts.map(t=>T.isHibernated(t));P.setBoolPref("folio.hibernate.lowMemory",false);for(const t of ts)g.removeTab(t);return JSON.stringify(out)"""
WAKE=r"""const T=w.FolioTabs,sp=Services.scriptSecurityManager.getSystemPrincipal(),t0=g.selectedTab,out={};
// Asked of the page itself: when its own document first drew text or a picture, and when it finished loading, counted from the click on the tab.
const ask=t=>new Promise(ok=>{const mm=t.linkedBrowser.messageManager,n="z"+Math.random();const f=e=>{mm.removeMessageListener(n,f);ok(e.data)};mm.addMessageListener(n,f);w.setTimeout(()=>ok(null),1500);
 mm.loadFrameScript("data:,"+encodeURIComponent(`{const p=content.performance,f=p.getEntriesByName("first-contentful-paint")[0],l=p.getEntriesByType("navigation")[0];sendAsyncMessage("${n}",{u:content.location.href,o:p.timeOrigin,f:f?f.startTime:0,l:l?l.loadEventEnd:0,h:content.document.documentElement.scrollHeight,x:content.document.body?.innerText.length})}`),false)});
for(const u of SITES){
 const t=g.addTab(u,{triggeringPrincipal:sp});g.selectedTab=t;await Z(9000);const r=[t.label.slice(0,50)];
 for(let k=0;k<3;k++){g.selectedTab=t0;await Z(1500);if(!T.hibernate(t,true)){r.push("not asleep");continue}await Z(1000);
  const s=w.performance.timeOrigin+w.performance.now();g.selectedTab=t;let a=null;
  for(const end=w.performance.now()+15000;w.performance.now()<end;){await Z(250);a=await ask(t);if(a&&a.u.startsWith("http")&&a.o>s-50&&a.f&&a.l)break}
  r.push(a&&a.o>s-50&&a.f?{firstDrawn:Math.round(a.o+a.f-s),loaded:a.l?Math.round(a.o+a.l-s):"over 15 s",text:a.x}:"no answer "+JSON.stringify(a));await Z(1500)}
 out[u.split("/")[2]]=r;g.selectedTab=t0;g.removeTab(t)}return JSON.stringify(out)"""
WAKE_SITES=["https://en.wikipedia.org/wiki/Web_browser","https://github.com/trending","https://www.bbc.com/news","https://www.theverge.com/","https://arstechnica.com/","https://www.reddit.com/r/firefox/"]
def wake():
    # One site per call: a single call may take 120 s at most.
    import json
    m=fresh("z2")
    for u in WAKE_SITES: run("wake "+u.split("/")[2],m,GZ+"const SITES="+json.dumps([u])+";"+WAKE)
def part_z(only=False):
    threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1",8914),Q).serve_forever,daemon=True).start()
    if only: wake(); return
    m=fresh("z1"); v=psutil.virtual_memory(); rec("Windows says free RAM percent",round(100*v.available/v.total))
    run("low memory",m,GZ+LOW); run("typed text",m,GZ+TEXT); wake()
