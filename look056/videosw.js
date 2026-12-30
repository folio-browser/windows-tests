// Smoother video: off = AV1 stays; on + card without AV1 = AV1 off; on + card with AV1 = stays; off again = back.
const w=Services.wm.getMostRecentWindow('navigator:browser'),wait=ms=>new Promise(r=>setTimeout(r,ms)),P=Services.prefs,V=w.FolioVideo;
const av1=()=>P.getBoolPref('media.av1.enabled'),out=[],bad=[];const ck=(n,got,want)=>{out.push(n+'='+got);if(got!==want)bad.push(n)};
ck('off at first',av1(),true);ck('switch default',P.getBoolPref('folio.video.smooth'),false);
P.setStringPref('folio.video.card',V.card()+'|help');P.setBoolPref('folio.video.smooth',true);V.check();ck('on, card without AV1',av1(),false);
const sup=()=>w.gBrowser.selectedBrowser.contentWindow?.MediaSource?.isTypeSupported('video/webm; codecs="av01.0.05M.08"');
P.setStringPref('folio.video.card',V.card()+'|fine');V.check();ck('on, card with AV1',av1(),true);
P.setStringPref('folio.video.card','other/card/1|help');V.check();ck('answer from another card ignored',av1(),true);
P.setStringPref('folio.video.card',V.card()+'|help');V.check();P.setBoolPref('folio.video.smooth',false);await wait(3400);ck('off again by itself',av1(),true);
ck('no user value left',P.prefHasUserValue('media.av1.enabled'),false);P.clearUserPref('folio.video.card');
return (bad.length?'FAIL '+bad.join('; '):'PASS')+' ['+out.join(', ')+']';
