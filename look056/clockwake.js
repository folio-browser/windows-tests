// After sleep the clock must be right at once. The page's Date is moved 7 minutes on (like a sleep), then the wake message is sent.
const w=Services.wm.getMostRecentWindow('navigator:browser'),wait=ms=>new Promise(r=>setTimeout(r,ms));
w.gBrowser.selectedTab=w.gBrowser.addTrustedTab('about:newtab');await wait(2500);
const c=w.gBrowser.selectedBrowser.contentWindow;if(!c?.FolioClock)return 'no clock page: '+w.gBrowser.currentURI.spec;
const label=()=>c.document.querySelector('[data-face]')?.getAttribute('aria-label');
if(new Date().getSeconds()>50)await wait(11000);
const before=label(),J=c.wrappedJSObject||c;
c.eval?0:0;const D=c.Date,off=7*60000;class F extends D{constructor(...a){a.length?super(...a):super(D.now()+off)}static now(){return D.now()+off}}
c.Date=F;await wait(300);const asleep=label();Services.obs.notifyObservers(null,'wake_notification');await wait(100);const after=label();c.Date=D;
const m=s=>{const x=/(\d+):(\d+)/.exec(s);return x?+x[1]*60+ +x[2]:NaN},d=((m(after)-m(before))%720+720)%720;
return (asleep===before&&d===7?'PASS':'FAIL')+' '+JSON.stringify({before,asleep,after});
