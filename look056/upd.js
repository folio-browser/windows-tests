// real notification, real layouts: which update buttons are visible, and do they overlap anything they shouldn't
const P=Services.prefs,R=document.documentElement,W=ms=>new Promise(r=>setTimeout(r,ms)),A=ChromeUtils.importESModule("resource://gre/modules/AppMenuNotifications.sys.mjs").AppMenuNotifications;
const out=[],ids=["folio-update-side","folio-update-bar","folio-update-corner"],keys=["island","sidebar.hidden","toolbar.sidebar","sidebar.icons","sidebar.right"];
const set=async M=>{R.removeAttribute("folio-peek");for(const k of keys)P.setBoolPref("folio."+k,!!M[k]);await W(1000)};
const box=id=>{const e=document.getElementById(id);if(!e)return null;const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!="hidden"?r:null};
const hit=(a,b)=>a&&b&&a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1;
const modes={vertical:[{"toolbar.sidebar":1},"side"],verticalIcons:[{"toolbar.sidebar":1,"sidebar.icons":1},"side"],verticalRight:[{"toolbar.sidebar":1,"sidebar.right":1},"side"],horizontal:[{},"side"],horizontalIcons:[{"sidebar.icons":1},"side"],island:[{island:1},"side"],islandIcons:[{island:1,"sidebar.icons":1},"side"],compact:[{"sidebar.hidden":1},"bar"],compactIcons:[{"sidebar.hidden":1,"sidebar.icons":1},"bar"],islandHidden:[{island:1,"sidebar.hidden":1},"corner"]};
let called=0;const main={callback(){called++},dismiss:true};
await set({"toolbar.sidebar":1});A.removeNotification(/./);await W(200);out.push((ids.some(i=>document.getElementById(i))?"FAIL":"ok  ")+" nothing there without an update");
for(const [n,[M,want]] of Object.entries(modes)){
  A.removeNotification(/./);await set(M);A.showNotification("update-restart",main,{callback(){},dismiss:true},{dismissed:true});await W(700);
  const vis=ids.filter(box).map(i=>i.slice(13)),b=box("folio-update-"+want),bad=[];
  for(const s of ["#folio-sidebar-bottom","#folio-sidebar-body","#folio-spaces","#urlbar-container","#PanelUI-menu-button",".titlebar-buttonbox-container"]){if(want=="corner")continue;const e=document.querySelector(s);if(e&&hit(b,e.getBoundingClientRect()))bad.push(s)}
  if(b&&(b.left<0||b.right>innerWidth||b.top<0))bad.push("off screen");
  out.push((vis.join()==want&&!bad.length?"ok   ":"FAIL ")+n+" shows "+vis.join()+(b?` ${b.left|0},${b.top|0} ${b.width|0}x${b.height|0}`:"")+" "+bad.join());
}
FolioUpdate.restart();out.push((called==1?"ok  ":"FAIL")+" click runs Firefox's own restart action once");
A.removeNotification(/./);await W(300);out.push((ids.some(i=>document.getElementById(i))?"FAIL":"ok  ")+" gone when the update is gone");
await set({"toolbar.sidebar":1});return "\n"+out.join("\n");
