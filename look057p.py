"""Locked passwords on real Windows, with a made-up Chrome profile (no real browser, no real passwords)."""
import sqlite3, win32crypt, base64, shutil
KINDS={"chrome":("Google","Chrome"),"brave":("BraveSoftware","Brave-Browser")}
def fake(rows,kind="chrome"):
    for k in KINDS.values(): shutil.rmtree(os.path.join(os.environ["LOCALAPPDATA"],*k,"User Data"),ignore_errors=True)
    ud=os.path.join(os.environ["LOCALAPPDATA"],*KINDS[kind],"User Data"); de=os.path.join(ud,"Default"); shutil.rmtree(ud,ignore_errors=True); os.makedirs(de)
    json.dump({"os_crypt":{"encrypted_key":base64.b64encode(b"DPAPI"+win32crypt.CryptProtectData(b"k"*32,None,None,None,None,0)).decode()},"profile":{"info_cache":{"Default":{"name":"Test"}},"last_used":"Default"}},open(os.path.join(ud,"Local State"),"w"))
    json.dump({},open(os.path.join(de,"Preferences"),"w"))
    c=sqlite3.connect(os.path.join(de,"Login Data")); c.execute("CREATE TABLE logins(origin_url VARCHAR,action_url VARCHAR,username_element VARCHAR,username_value VARCHAR,password_element VARCHAR,password_value BLOB,signon_realm VARCHAR,scheme INTEGER,date_created INTEGER,times_used INTEGER,blacklisted_by_user INTEGER)")
    for i,locked in enumerate(rows):
        v=b"v20"+bytes(range(60)) if locked else win32crypt.CryptProtectData(b"open-sesame",None,None,None,None,0)
        u=f"https://site{i}.example"; c.execute("INSERT INTO logins VALUES(?,?,?,?,?,?,?,0,13380000000000000,1,0)",(u+"/login",u+"/login","u",f"user{i}","p",v,u+"/"))
    c.commit(); c.close()
DIRECT=W+"""const {MigrationUtils:U}=ChromeUtils.importESModule('moz-src:///browser/components/migration/MigrationUtils.sys.mjs');
const m=await U.getMigrator('chrome');if(!m)return 'no chrome migrator';const ps=await m.getSourceProfiles(),p=ps?ps[0]:null,out=[];
await new Promise(r=>{m.migrate(U.resourceTypes.PASSWORDS,false,p,(t,ok,d)=>{out.push([t===U.resourceTypes.PASSWORDS,ok,d?.locked??null]);r()});setTimeout(r,20000)});await wait(800);
return JSON.stringify({profile:p?.id,out,saved:(await Services.logins.getAllLogins()).map(l=>l.username)})"""
WIZ=W+"""const {MigrationUtils:U}=ChromeUtils.importESModule('moz-src:///browser/components/migration/MigrationUtils.sys.mjs');
U.showMigrationWizard(w,{tabModal:true,entrypoint:U.MIGRATION_ENTRYPOINTS.PASSWORDS,migratorKey:'brave'});
let wz,s;for(let i=0;i<60&&!s?.querySelector('#import');i++){await wait(300);const d=w.gBrowser.getTabDialogBox(w.gBrowser.selectedBrowser).getContentDialogManager()._dialogs[0];wz=d?._frame?.contentDocument?.querySelector('migration-wizard');s=wz?.openOrClosedShadowRoot}
if(!s)return 'no import window';const deck=s.querySelector('#wizard-deck');for(let i=0;i<40&&deck.getAttribute('selected-view')!='page-selection';i++)await wait(300);
const who=s.querySelector('#migrator-name').textContent.trim();s.querySelector('#import').click();
const row=()=>s.querySelector("[name='page-progress'] [data-resource-type='PASSWORDS']");for(let i=0;i<60;i++){await wait(300);if(row()?.querySelector('.message-text')?.textContent.trim())break}await wait(600);
return JSON.stringify({who,view:deck.getAttribute('selected-view'),passwords:row()?.querySelector('.message-text')?.textContent.trim(),fits:row()?row().scrollWidth<=row().clientWidth+1:null})"""
def passwords(tag):
    for n,rows,want in (("locked",[1,1],("Locked by that browser",)),("mixed",[1,0,1],("1 brought over","2 locked"))):
        fake(rows); m=fresh("pw-"+n); run(f"{tag} passwords {n}: import code",m,DIRECT)
        fake(rows,"brave"); m=fresh("pwz-"+n); run(f"{tag} passwords {n}: import window",m,WIZ); shot(f"5-{tag}-passwords-{n}")
        got=str(R.get(f"{tag} passwords {n}: import window")); rec(f"{tag} passwords {n}: message", "PASS" if all(x in got for x in want) else "no message")
