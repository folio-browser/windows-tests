# Part q: the clock's ANIMATED minute change on all nine faces, against a freshly drawn clock at the same time;
# the page picture on a 125% screen and in a private window.
src=open("look057n.py",encoding="utf8").read().split("def part_n")[0]; exec(src)
MIN=r"""await ww(600);await open('about:folio-newtab');const c=gBrowser.selectedBrowser.contentWindow,D=c.Date;
const at=(h,mi)=>{const n=new D(2026,11,27);n.setHours(h,mi,30,0);return n.getTime()};let T=at(9,59);class F extends D{constructor(...a){a.length?super(...a):super(T)}static now(){return T}}c.Date=F;
const wake=()=>Services.obs.notifyObservers(null,'wake_notification'),A='folio.newtab.clockAccent';
// Changing the color setting runs clock.update() -> tick(), the same animated tick as the minute timer.
const tick=()=>P.setBoolPref(A,!P.getBoolPref(A,false));
const calmNow=c.matchMedia('(prefers-reduced-motion: reduce)').matches;say(calmNow===CALM,'page sees reduced motion '+calmNow);
const flat=s=>s.replace(/ class=""/g,'').replace(/ class="(fc-dial|fc-dial still)"/g,' class="fc-dial"');
const FACES=['thin','stack','wide','serif','dots','flip','dial','words','hollow'];
for(const f of FACES){P.setStringPref('folio.newtab.clockFace',f);await ww(700);const h=c.document.querySelector('.clock');if(h.dataset.face!==f){say(false,f+': face did not change');continue}
 for(const [h1,m1,h2,m2] of [[9,59,10,0],[12,59,13,0],[14,7,14,8]]){
  T=at(h1,m1);wake();await ww(60);const a=h.getAttribute('aria-label');T=at(h2,m2);tick();await ww(120);
  const moving=h.getAnimations({subtree:true}).filter(x=>x.transitionProperty!=='color'&&x.transitionProperty!=='fill'&&x.playState==='running').length;
  await ww(780);const b=h.getAttribute('aria-label'),st=h.querySelectorAll('.fc-stage');
  const box=c.document.createElement('div');box.style.cssText='position:fixed;left:0;top:0;visibility:hidden';c.document.body.append(box);c.FolioClock.mount(box,{fixed:{face:f}});
  const same=flat(st[0].innerHTML)===flat(box.querySelector('.fc-stage').innerHTML);box.remove();
  const ok=a!==b&&st.length===1&&same&&(CALM?moving===0:moving>0||(f==='dots'&&h1!==14));
  say(ok,f+': '+a+' > '+b+', moving parts '+moving+', like a fresh clock '+same+', shows '+st[0].textContent.replace(/\s+/g,' '))}}
c.Date=D;wake();return '\n'+out.join('\n')"""
PIC=r"""P.setBoolPref('browser.download.useDownloadDir',true);P.setIntPref('browser.download.folderList',2);P.setStringPref('browser.download.dir','C:\\pics');
const look=async f=>{const bm=await createImageBitmap(new Blob([await IOUtils.read(f)])),k=new OffscreenCanvas(bm.width,bm.height),x=k.getContext('2d');x.drawImage(bm,0,0);const s=bm.height/10800,miss=[];for(let i=0;i<12;i++){const d=x.getImageData(100*s|0,(i*900+100)*s|0,1,1).data;if(!(d[0]>200&&d[1]<60))miss.push(i+1)}return [miss,bm.width+'x'+bm.height]};
"""
def part_q(swapped):
    if swapped:
        kill(); sys.path.insert(0,"swap"); from swap import swap; rec("swapped",swap(D))
    os.makedirs(r"C:\pics",exist_ok=True)
    m=fresh("q1")
    for calm in (0,1):
        run("minute change, reduced motion "+("on" if calm else "off"),m,HEAD+f"const CALM={'true' if calm else 'false'};Services.prefs.setIntPref('ui.prefersReducedMotion',{calm});"+MIN)
    run("page picture on a 125% screen",m,HEAD+PIC+r"""P.setStringPref('layout.css.devPixelsPerPx','1.25');await ww(1500);const t=await open(U+'/lazy');const f=await FolioActions.savePagePicture(t);P.clearUserPref('layout.css.devPixelsPerPx');if(!f)return 'FAIL nothing saved';
const [miss,size]=await look(f);return (miss.length?'FAIL':'ok  ')+' '+size+', pictures missing: '+(miss.join()||'none')""")
    run("page picture in a private window",m,HEAD+PIC+r"""const {Downloads:DL}=ChromeUtils.importESModule('resource://gre/modules/Downloads.sys.mjs');const n=async k=>(await (await DL.getList(DL[k])).getAll()).length;const pub=await n('PUBLIC'),pri=await n('PRIVATE');
const w=OpenBrowserWindow({private:true});await ww(5000);const t=w.gBrowser.addTab(U+'/lazy',{triggeringPrincipal:sp});w.gBrowser.selectedTab=t;await ww(3000);const f=await w.FolioActions.savePagePicture(t);if(!f)return 'FAIL nothing saved';const [miss,size]=await look(f);
const p2=await n('PUBLIC'),r2=await n('PRIVATE');w.close();return (miss.length||p2!==pub||r2!==pri+1?'FAIL':'ok  ')+' '+size+', missing: '+(miss.join()||'none')+', normal download list '+pub+' > '+p2+', private list '+pri+' > '+r2""")
