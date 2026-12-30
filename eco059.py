"""Windows efficiency mode for background tabs, on real Windows (decision 4). Asks WINDOWS (not Folio) what each tab's process runs at:
  silent page doing work -> lowered + efficiency mode in the background, normal again at once when opened
  page with sound, page with video, page in a call -> what they get in the background, and whether they keep working
  download and page timers -> speed with its tab in front and in the background."""
import sys,ctypes,threading,http.server,io,wave,math,struct
from ctypes import wintypes as wt
sys.argv=[sys.argv[0],"none"]
exec(open("look057.py",encoding="utf8").read().split("HITS=[]")[0])
k=ctypes.WinDLL("kernel32",use_last_error=True); k.OpenProcess.restype=wt.HANDLE; k.GetPriorityClass.argtypes=[wt.HANDLE]; k.CloseHandle.argtypes=[wt.HANDLE]
k.GetProcessInformation.argtypes=[wt.HANDLE,ctypes.c_int,ctypes.c_void_p,wt.DWORD]
class PT(ctypes.Structure): _fields_=[("v",wt.ULONG),("c",wt.ULONG),("s",wt.ULONG)]
NAMES={0x40:"idle",0x4000:"below normal",0x20:"normal",0x8000:"above normal",0x80:"high"}
def level(pid):
    h=k.OpenProcess(0x1000|0x0200,False,pid) or k.OpenProcess(0x1000,False,pid)
    if not h: return "no access %d"%ctypes.get_last_error()
    p=PT(1,0,0); ok=k.GetProcessInformation(h,4,ctypes.byref(p),ctypes.sizeof(p)); e=ctypes.get_last_error(); c=k.GetPriorityClass(h); k.CloseHandle(h)
    return NAMES.get(c,hex(c))+(" + efficiency" if p.s&1 else "" if ok else " (efficiency unknown, error %d)"%e)
def tone():
    b=io.BytesIO(); w=wave.open(b,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
    w.writeframes(b"".join(struct.pack("<h",int(9000*math.sin(i*.0627))) for i in range(44100*10))); w.close(); return b.getvalue()
WAV=tone(); SIZE=600*2**20; BLOCK=os.urandom(2**20)
TICK="<script>let n=0;const c=document.createElement('canvas');setInterval(()=>{n++;const t=performance.now();while(performance.now()-t<30);document.title=NAME+' '+n},100)</script>"
CALL="""<audio id=a autoplay></audio><script>(async()=>{try{const x=new AudioContext(),o=x.createOscillator(),d=x.createMediaStreamDestination();o.connect(d);o.start();
const p=new RTCPeerConnection(),q=new RTCPeerConnection();p.onicecandidate=e=>e.candidate&&q.addIceCandidate(e.candidate);q.onicecandidate=e=>e.candidate&&p.addIceCandidate(e.candidate);
q.ontrack=e=>{a.srcObject=new MediaStream([e.track]);a.play().catch(z=>0)};p.addTrack(d.stream.getAudioTracks()[0]);
await p.setLocalDescription(await p.createOffer());await q.setRemoteDescription(p.localDescription);await q.setLocalDescription(await q.createAnswer());await p.setRemoteDescription(q.localDescription);
let last=0;setInterval(async()=>{let r=0;(await q.getStats()).forEach(s=>{if(s.type=='inbound-rtp')r=s.packetsReceived});document.title='call '+p.connectionState+' '+(r-last)+' packets/s';last=r},1000)}catch(e){document.title='call ERR '+e}})()</script>"""
VID="""<video id=v muted autoplay></video><script>const c=document.createElement('canvas');c.width=640;c.height=360;const g=c.getContext('2d');let i=0;setInterval(()=>{g.fillStyle='hsl('+(i++%360)+' 80% 50%)';g.fillRect(0,0,640,360)},33);
v.srcObject=c.captureStream(30);v.play();setInterval(()=>{document.title='video '+v.currentTime.toFixed(1)},500)</script>"""
PAGE={"silent":TICK.replace("NAME","'silent'"),"front":"<h1>front</h1>","call":CALL,"video":VID,
 "sound":"<audio id=a src=/t.wav loop autoplay></audio><script>setInterval(()=>{document.title='sound '+a.currentTime.toFixed(1)+(a.paused?' paused':'')},500)</script>"}
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        n=s.path.strip("/")
        if n=="big":
            s.send_response(200); s.send_header("Content-Type","application/octet-stream"); s.send_header("Content-Disposition","attachment; filename=big.bin"); s.send_header("Content-Length",str(SIZE)); s.end_headers()
            try:
                for _ in range(SIZE//2**20): s.wfile.write(BLOCK)
            except OSError: pass
            return
        b,t=(WAV,"audio/wav") if n=="t.wav" else (("<!doctype html><title>%s</title>"%n+PAGE.get(n,"")).encode(),"text/html")
        s.send_response(200); s.send_header("Content-Type",t); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
    def log_message(s,*a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1",8951),H).serve_forever,daemon=True).start()
kill(); L.PROF=r"C:\eco"; os.makedirs(L.PROF,exist_ok=True); m=start()
rec("build",m.js("return Services.appinfo.appBuildID"))
rec("setting",m.js("return Services.prefs.getBoolPref('dom.ipc.processPriorityManager.backgroundUsesEcoQoS')"))
m.js("""const s=(k,v)=>Services.prefs['set'+(typeof v=='string'?'String':typeof v=='number'?'Int':'Bool')+'Pref'](k,v);
s('network.dns.localDomains','silent.test,front.test,call.test,video.test,sound.test');s('media.autoplay.default',0);s('media.autoplay.blocking_policy',0);s('media.peerconnection.ice.loopback',true);
s('media.peerconnection.ice.obfuscate_host_addresses',false);s('browser.download.useDownloadDir',true);s('browser.download.alwaysOpenPanel',false);s('dom.security.https_first',false);s('dom.security.https_only_mode',false);return 1""")
OPEN=W+"w.T=w.T||{};const t=w.gBrowser.addTrustedTab('http://%s.test:8951/%s');w.T['%s']=t;w.gBrowser.selectedTab=t;await wait(4000);return t.label"
for n in ("silent","sound","video","call","front"): rec("opened "+n,m.js(OPEN%(n,n,n)))
ASK=W+"return JSON.stringify(Object.fromEntries(Object.entries(w.T).map(([n,t])=>[n,[t.linkedBrowser.browsingContext.currentWindowGlobal.osPid,t.label,t.soundPlaying]])))"
def look(name):
    a=json.loads(m.js(ASK)); rec(name,{n:dict(process=v[0],windows_says=level(v[0]),title=v[1],sound_icon=v[2]) for n,v in a.items()}); return a
time.sleep(5); look("front tab open, others behind it"); time.sleep(10); look("10 s later (sound, call, video and counter must have moved)")
def pick(n): m.js(W+"w.gBrowser.selectedTab=w.T['%s'];return 1"%n)
pick("silent"); time.sleep(.5); look("silent tab opened, 0.5 s later"); pick("front"); time.sleep(1); look("back to front tab, 1 s later")
def download(where):
    f=r"C:\eco\dl-%s.bin"%where
    m.js("const {Downloads}=ChromeUtils.importESModule('resource://gre/modules/Downloads.sys.mjs');globalThis.dl=null;Services.wm.getMostRecentWindow('navigator:browser').DLT=null;const w=Services.wm.getMostRecentWindow('navigator:browser');const d=await Downloads.createDownload({source:'http://silent.test:8951/big',target:%s});const t=Date.now();w.DLR=null;d.start().then(()=>w.DLR=(Date.now()-t)/1000,e=>w.DLR='ERR '+e);return 1"%json.dumps(f))
    for _ in range(240):
        time.sleep(.5); r=m.js(W+"return w.DLR")
        if r is not None: break
    ok=os.path.exists(f) and os.path.getsize(f)==SIZE; return dict(seconds=r,complete=ok,MB_per_s=round(SIZE/2**20/r) if isinstance(r,(int,float)) and r else None)
for i in (1,2):
    pick("silent"); time.sleep(1); rec("download %d, its page in front"%i,download("a%d"%i)); pick("front"); time.sleep(1); rec("download %d, its page in the background"%i,download("b%d"%i))
rec("main program runs at",m.js("return Services.appinfo.processID")); rec("main program level",level(R["main program runs at"])); shot("eco"); kill()
