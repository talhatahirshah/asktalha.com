/* Counts page views, use of buttons and menus, and WhatsApp/email taps for asktalha.com. No cookies, no names, no typed text.
   Sends to our own server (HATZOL repo: tele/api/public/site-hit.php); the counter's files hold no IP address.
   Respects "Do not track". Open any page with ?notrack=1 to leave your own phone or computer out, ?notrack=0 to undo. */
(function(){
  /* the address as it was opened: some pages rewrite it while loading */
  var nav=(performance.getEntriesByType&&performance.getEntriesByType('navigation')[0]||{}).name||location.href;
  var q=new URL(nav).searchParams,off=q.get('notrack');
  try{
    if(off==='1')localStorage.setItem('notrack','1');
    if(off==='0')localStorage.removeItem('notrack');
    if(localStorage.getItem('notrack'))return;
  }catch(e){if(off==='1')return}
  if(!/(^|\.)asktalha\.com$/.test(location.hostname)||navigator.webdriver||navigator.doNotTrack==='1'||navigator.globalPrivacyControl||!navigator.sendBeacon)return;
  var ref='';try{ref=document.referrer?new URL(document.referrer).hostname:''}catch(e){}
  var home=['phase','beds','size','building','community'].some(function(k){return q.has(k)})?1:0,used=false;
  function hit(e){navigator.sendBeacon('https://dxblookup.hatzol.com/api/public/site-hit.php',JSON.stringify({e:e,p:location.pathname,r:ref,u:q.get('utm_source')||'',l:home}))}
  function use(){if(!used){used=true;hit('use')}}
  hit('view');
  document.addEventListener('click',function(ev){
    if(!ev.isTrusted||!ev.target.closest)return;
    var a=ev.target.closest('a[href]');
    if(a){if(/^https:\/\/wa\.me\//.test(a.href))hit('wa');else if(/^mailto:/.test(a.href))hit('mail');return}
    if(ev.target.closest('button'))use();
  },true);
  document.addEventListener('change',function(ev){if(ev.isTrusted)use()},true);
})();
