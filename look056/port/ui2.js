const ww=ms=>new Promise(r=>setTimeout(r,ms));const P=Services.prefs;const o=[];const root=document.documentElement;const W=()=>Math.round(document.getElementById('folio-sidebar').getBoundingClientRect().width)+' hiddenAttr='+root.hasAttribute('folio-sidebar-hidden')+' icons='+root.hasAttribute('folio-sidebar-icons');
P.setBoolPref('folio.sidebar.icons',true);await ww(900);o.push('icons only: '+W());FolioSidebar.openSpaceForm(null);await ww(1300);o.push('form over icons: '+W());
return o.join('\n')
