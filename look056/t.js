const w0=Services.wm.getMostRecentWindow('navigator:browser'),wait=ms=>new Promise(r=>setTimeout(r,ms)),P=Services.prefs,win=Services.appinfo.OS=='WINNT';
const out=[],bad=[];const {CustomizableUI:C}=ChromeUtils.importESModule('moz-src:///browser/components/customizableui/CustomizableUI.sys.mjs');
const chk=(w,n,o={})=>{const d=w.document,vis=s=>{const e=d.querySelector(s);if(!e||w.getComputedStyle(e).display=='none')return null;const b=e.getBoundingClientRect();return b.width>4&&b.height>4&&b.right>0&&b.left<w.innerWidth&&b.bottom>0&&b.top<w.innerHeight?b:null};
const c=vis('#nav-bar .titlebar-close')||vis('#folio-winbar button:last-child')||vis('#folio-winbar'),m=[vis('#PanelUI-menu-button'),vis('#folio-side-menu')],nm=m.filter(Boolean).length,url=vis('#urlbar-container');
const e=[];if(win&&!o.nobtn&&!(c&&c.top<12))e.push('buttons '+(c?Math.round(c.left)+','+Math.round(c.top):'none'));
if(o.nomenu?nm:!nm)e.push('menus '+nm);if(!o.island&&!url)e.push('no address');if(!P.getBoolPref('sidebar.verticalTabs'))e.push('verticalTabs off');if(!o.popup&&C.getPlacementOfWidget('folio-side-downloads')==null)e.push('downloads lost');
if(!o.popup&&!d.getElementById('PersonalToolbar').collapsed)e.push('bookmarks bar open');
out.push(n+': '+(e.length?'FAIL '+e.join('; '):'ok')+' [btn '+(c?Math.round(c.left)+','+Math.round(c.top):'-')+' menus '+nm+']');if(e.length)bad.push(n)};
w0.document.documentElement.removeAttribute('folio-tiling');
const L={vertical:[1,0,0],island:[0,1,0],compact:[0,0,1],horizontal:[0,0,0]};
for(const k in L){const [v,i,h]=L[k],o={island:!!i};P.setBoolPref('folio.toolbar.sidebar',!!v);P.setBoolPref('folio.island',!!i);P.setBoolPref('folio.sidebar.hidden',!!h);await wait(600);chk(w0,k,o);C.reset();await wait(900);chk(w0,k+' + restore',o);
const w=w0.openDialog('chrome://browser/content/browser.xhtml','_blank','chrome,dialog=no,resizable,menubar=no,toolbar=no,location=no,width=1000,height=700','about:blank');await wait(1700);w.document.documentElement.removeAttribute('folio-tiling');chk(w,k+' popup',{popup:1,nobtn:1});w.gBrowser.addTrustedTab('about:blank');await wait(500);chk(w,k+' popup 2 tabs',{popup:1});w.close();await wait(200)}
P.setBoolPref('folio.sidebar.hidden',false);P.setBoolPref('folio.toolbar.sidebar',true);await wait(500);
w0.gNavToolbox.removeAttribute('tabs-hidden');await wait(200);chk(w0,'vertical, tab strip mark gone');w0.gNavToolbox.setAttribute('tabs-hidden','true');
P.setBoolPref('folio.hide.menu',true);await wait(400);chk(w0,'user hid menu',{nomenu:1});P.clearUserPref('folio.hide.menu');await wait(400);chk(w0,'user shows menu');
const b=w0.document.getElementById('PanelUI-menu-button');b.style.setProperty('display','none','important');await wait(400);chk(w0,'menu lost');b.style.removeProperty('display');await wait(400);chk(w0,'menu back');
return [win?'WINDOWS':'LINUX',...out,'FAILS: '+bad.length];
