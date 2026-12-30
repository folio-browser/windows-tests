# Last changelog lines on real Windows. Run by look057.py part g.
import http.server as hs
PG={"/tall":"<title>tall page</title><body style='margin:0;height:3000px;background:linear-gradient(#fff,#08f)'><h1>top</h1>",
"/huge":"<title>huge page</title><body style='margin:0;height:40000px;background:#fff'><h1>top</h1>",
"/dark":"<title>dark</title><style>body{background:#101418;color:#eee}</style><h1>already dark</h1><p>text</p>",
"/light":"<title>light</title><style>body{background:#fff;color:#111}</style><h1>light</h1><p>text</p>"}
if "G" not in globals():  # one server for every part: Windows lets a second one bind the same port, and the old one keeps answering
    class G(hs.BaseHTTPRequestHandler):
        def do_GET(s):
            b=("<!doctype html><meta charset=utf8>"+PG.get(s.path.split("?")[0],"<title>x</title>x")).encode(); s.send_response(200); s.send_header("Content-Type","text/html"); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
        def log_message(s,*a): pass
    threading.Thread(target=hs.ThreadingHTTPServer(("127.0.0.1",8951),G).serve_forever,daemon=True).start()
HEAD="const P=Services.prefs,ww=ms=>new Promise(r=>setTimeout(r,ms)),sp=Services.scriptSecurityManager.getSystemPrincipal(),out=[];const say=(ok,t)=>out.push((ok?'ok   ':'FAIL ')+t);const U='http://localhost:8951';const open=async(u,ms=2500)=>{const t=gBrowser.addTab(u,{triggeringPrincipal:sp});gBrowser.selectedTab=t;await ww(ms);return t};"
def here(m):  # point page scripts at the selected tab
    h=m.js("const {NavigableManager:N}=ChromeUtils.importESModule('chrome://remote/content/shared/NavigableManager.sys.mjs');return N.getIdForBrowser(gBrowser.selectedBrowser)"); m.call("WebDriver:SwitchToWindow",{"handle":h})
def part_g():
    m=fresh("g1"); m.js(HEAD+"await open('about:folio-newtab');return 1"); bad=0; res=[]
    for f in "thin stack wide serif dots flip dial words hollow".split():
        for z in "sml":
            m.js(f"Services.prefs.setStringPref('folio.newtab.clockFace','{f}');Services.prefs.setStringPref('folio.newtab.clockSize','{z}');return 1"); time.sleep(.9)
            v=m.js("const h=document.querySelector('.clock'),c=h?.querySelector('.fc')||h;if(!h)return 'no clock';const r=c.getBoundingClientRect();return [h.dataset.face,h.getAttribute('aria-label')||'',r.x,r.y,r.width,r.height,innerWidth,innerHeight,document.documentElement.scrollWidth]",True)
            ok=isinstance(v,list) and v[0]==f and bool(re.match(r"\d+:\d\d",v[1])) and v[4]>20 and v[5]>10 and v[2]>=-1 and v[3]>=-1 and v[2]+v[4]<=v[6]+1 and v[3]+v[5]<=v[7]+1 and v[8]<=v[6]
            bad+=not ok; res.append(("ok   " if ok else "FAIL ")+f"{f} {z} "+str([round(x) if isinstance(x,float) else x for x in v] if isinstance(v,list) else v))
            if z=="m": shot("clock-"+f)
    rec("clocks 9x3",f"{bad} bad\n"+"\n".join(res))
    os.makedirs(r"C:\pics",exist_ok=True)
    run("page picture",m,HEAD+r"""P.setBoolPref('browser.download.useDownloadDir',true);P.setIntPref('browser.download.folderList',2);P.setStringPref('browser.download.dir','C:\\pics');
for(const [p,h,cut] of [['/tall',3021,false],['/huge',40000,true]]){const t=await open(U+p);const f=await FolioActions.savePagePicture(t);await ww(500);if(!f){say(false,p+' nothing saved');continue}
 const b=await IOUtils.read(f),d=new DataView(b.buffer,b.byteOffset),dpr=devicePixelRatio;const W=d.getUint32(16),H=d.getUint32(20);const toast=document.querySelector('#folio-notice,#folio-toast')?.textContent||'';
 say(b[1]==80&&W>300&&(cut?H>5000&&H<h*dpr:Math.abs(H-h*dpr)<3),p+' '+W+'x'+H+' '+b.length+' bytes');say(cut==/Saved the top part/.test(toast),p+' says: '+toast)}
return '\n'+out.join('\n')""")
    run("copy link and share",m,HEAD+r"""const clip=()=>{const c=Cc['@mozilla.org/widget/clipboard;1'].getService(Ci.nsIClipboard),t=Cc['@mozilla.org/widget/transferable;1'].createInstance(Ci.nsITransferable);t.init(null);t.addDataFlavor('text/plain');c.getData(t,c.kGlobalClipboard);const o={};t.getTransferData('text/plain',o);return o.value.QueryInterface(Ci.nsISupportsString).data};
const t=await open(U+'/light?utm_source=abc&id=7');FolioActions.copyURL();await ww(500);say(clip()==U+'/light?id=7','Copy link, tracking part removed: '+clip());
FolioShare.open(t);await ww(1500);const c=document.getElementById('folio-share-card');say(!!c,'share card opens');if(c){const r=c.getBoundingClientRect(),q=c.querySelector('img');say(r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight,'card inside the window '+(r.width|0)+'x'+(r.height|0));say(q?.naturalWidth>0,'QR code drawn '+q?.naturalWidth);
 [...c.querySelectorAll('button')].find(b=>/Markdown/.test(b.textContent)).click();await ww(400);say(/^\[light\]\(http:\/\/localhost:8951\/light\?id=7\)$/.test(clip()),'Markdown: '+clip());say(!document.getElementById('folio-share-card'),'card closes after copying')}
return '\n'+out.join('\n')""")
    m.js(HEAD+"const t=await open(U+'/light');FolioShare.open(t);await ww(1200);return 1"); shot("share"); m.js("document.getElementById('folio-share-card')?.remove();return 1")
    run("ask panel",m,HEAD+r"""const t=await open(U+'/light');PopupNotifications.show(t.linkedBrowser,'folio-test','Allow localhost to use your camera?','geo-notification-icon',{label:'Allow',accessKey:'A',callback(){}},[{label:'Block',accessKey:'B',callback(){}}],{dismissed:false,persistent:true});await ww(1500);
const lum=c=>{const v=c.match(/[\d.]+/g).slice(0,3).map(x=>{x/=/^color/.test(c)?1:255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]},ratio=(a,b)=>{a=lum(a);b=lum(b);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)};
const n=PopupNotifications.panel.firstElementChild;for(const b of [n?.button,n?.secondaryButton]){if(!b){say(false,'button missing');continue}const E=[b,...b.querySelectorAll('*'),...(b.shadowRoot?.querySelectorAll('*')||[])].find(e=>!/, *0\)|transparent/.test(getComputedStyle(e).backgroundColor))||b,s=getComputedStyle(E),r=b.getBoundingClientRect(),a=/, *0\)|\/ *0\)/.test(s.backgroundColor);const k=a?-1:ratio(s.color,s.backgroundColor);say(r.width>40&&(a||k>=4.5),(b.label||b.textContent)+' '+(r.width|0)+'x'+(r.height|0)+' '+s.color+' on '+s.backgroundColor+' contrast '+k.toFixed(1))}
return '\n'+out.join('\n')"""); shot("ask")
    run("error page",m,HEAD+r"""PopupNotifications.panel.hidePopup();const t=await open('http://localhost:1/',3000);t.linkedBrowser.focus();return t.linkedBrowser.documentURI.spec.slice(0,60)""")
    try: here(m); v=m.js("const f=n=>n.nodeType==3?n.data:/^(STYLE|SCRIPT)$/.test(n.nodeName)?'':[...(n.shadowRoot?n.shadowRoot.childNodes:[]),...n.childNodes].map(f).join(' ');return f(document.body).replace(/\\s+/g,' ').trim()",True); rec("error page text",("FAIL " if "Firefox" in v or "Folio" not in v else "ok   ")+v[:500])
    except Exception as e: rec("error page text","SCRIPT ERROR "+str(e)[:200])
    shot("error")
    run("sidebar scroll",m,HEAD+r"""for(let i=0;i<40;i++)gBrowser.addTab(U+'/light?'+i,{triggeringPrincipal:sp,createLazyBrowser:true,allowInheritPrincipal:true});await ww(2500);const l=document.getElementById('folio-sidebar-tabs'),room=l.scrollHeight-l.clientHeight,sel=gBrowser.selectedTab;out.push('room to scroll '+room+', row height '+(l.querySelector('.folio-tab,[role=tab]')?.getBoundingClientRect().height|0));l.scrollTop=0;await ww(300);
const r=l.getBoundingClientRect();windowUtils.sendWheelEvent(r.left+60,r.top+80,0,3,0,1,0,0,3,0);await ww(1200);if(room>10)say(l.scrollTop>0,'wheel moves the list to '+(l.scrollTop|0));say(gBrowser.selectedTab==sel,'the open tab stays open');return '\n'+out.join('\n')"""); shot("scroll")
    m=fresh("g2"); run("25 closed tabs",m,HEAD+r"""const ts=[];for(let i=0;i<26;i++)ts.push(gBrowser.addTab(U+'/light?n='+i,{triggeringPrincipal:sp}));await ww(7000);for(const t of ts){gBrowser.removeTab(t);await ww(40)}await ww(1500);const n=SessionStore.getClosedTabCountForWindow(window);say(n==25,'remembered '+n);for(let i=0;i<25;i++){SessionStore.undoCloseTab(window,0);await ww(60)}await ww(4000);
const got=new Set([...gBrowser.tabs].map(t=>(SessionStore.getTabState(t).match(/light\?n=(\d+)/)||[])[1]).filter(Boolean));say(got.size==25,'came back '+got.size);return '\n'+out.join('\n')""")
    run("grey wallpaper",m,HEAD+r"""for(const [n,c] of [['mid grey','#808080'],['dark grey','#2b2b2b'],['light grey','#d0d0d0'],['blue','#2255cc']]){const k=new OffscreenCanvas(640,400),x=k.getContext('2d');x.fillStyle=c;x.fillRect(0,0,640,400);x.fillStyle='rgba(255,255,255,.2)';x.fillRect(0,0,320,200);await FolioTheme.setWallpaper(await k.convertToBlob({type:'image/png'}));await ww(2500);
const a=getComputedStyle(document.documentElement).getPropertyValue('--folio-accent').trim(),pal=P.getStringPref('folio.theme.palette','');const e=document.createElement('i');e.style.color=a;document.documentElement.append(e);const v=getComputedStyle(e).color.match(/[\d.]+/g).slice(0,3).map(Number);e.remove();const ch=Math.max(...v)-Math.min(...v);say(n=='blue'?ch>25:ch<=3,n+' accent '+a+' spread '+ch.toFixed(1))}
return '\n'+out.join('\n')"""); shot("wall")
    m=fresh("g3"); run("restart button",m,J("upd.js")); shot("upd")
    m=fresh("g4"); m.js("const k=new OffscreenCanvas(640,400),x=k.getContext('2d');x.fillStyle='#2255cc';x.fillRect(0,0,640,400);await FolioTheme.setWallpaper(await k.convertToBlob({type:'image/png'}));await new Promise(r=>setTimeout(r,2500));return 1"); m.js(HEAD+"await open(U+'/light');return 1"); Q="const d=document;return getComputedStyle(d.body).backgroundColor+' | html '+getComputedStyle(d.documentElement).backgroundColor+' | recolored '+!!(d.querySelector('.darkreader')||d.documentElement.hasAttribute('data-darkreader-mode'))"
    here(m); a=m.js(Q,True); m.js(HEAD+"await open(U+'/dark');return 1"); here(m); b=m.js(Q,True); rec("dark site keeps colors",("ok   " if b.startswith("rgb(16, 20, 24)") and not a.startswith("rgb(255, 255, 255)") else "FAIL ")+"dark: "+b+"\nlight: "+a); shot("dark")
    m.js(HEAD+"await open('about:folio#privacy',3500);return 1"); here(m)
    v=m.js("const b=[...document.querySelectorAll('[role=switch]')].find(b=>b.querySelector('.row-label')?.textContent==='Strict privacy');if(!b)return 'no switch';const was=b.getAttribute('aria-checked');b.scrollIntoView({block:'center'});b.click();await new Promise(r=>setTimeout(r,800));return was+' > '+b.getAttribute('aria-checked')",True)
    p=m.js("const P=Services.prefs;return [P.getBoolPref('folio.privacy.strict',false),P.getBoolPref('privacy.resistFingerprinting'),P.getBoolPref('privacy.sanitize.sanitizeOnShutdown')].join()"); rec("strict on",("ok   " if v=="false > true" and p=="true,true,true" else "FAIL ")+str(v)+" "+str(p)); shot("strict")
    m.js(HEAD+"await open(U+'/light?s',3000);return 1"); here(m)
    rec("strict seen by a site",m.js("return Intl.DateTimeFormat().resolvedOptions().timeZone+' | '+navigator.userAgent+' | '+innerWidth+'x'+innerHeight",True))
