const ww=ms=>new Promise(r=>setTimeout(r,ms)); Services.prefs.setBoolPref('folio.seethrough',false);await ww(3500);return 'off'
