/* "Get my exact price" form (consent wording cv1: if the label changes, add a new version in tele/includes/site_leads.php SLD_CONSENT) under each area page's home tool (#home). An owner leaves a name and WhatsApp number and
   ticks consent; it goes to Talha's CRM on our own server (HATZOL repo: tele/api/public/site-lead.php) and he replies on
   WhatsApp. What the owner looked at (from the WhatsApp button's text and the value guide) goes with it. No cookies.
   Privacy: /privacy/. */
(function(){
  var API='https://dxblookup.hatzol.com/api/public/site-lead.php', started=Date.now();
  function ctx(home){
    var wa=home.querySelector('a[href*="wa.me/"]'),t='';
    try{t=new URL(wa.href).searchParams.get('text')||''}catch(e){}
    t=t.replace(/^Hi Talha,?\s*/i,'').replace(/[^.?]*\?/g,'').replace(/\b[A-Za-z ]+:\s*(?=[A-Z][a-z]+:|$)/g,'').replace(/\s+/g,' ').trim();
    var g=(home.innerText.match(/≈\s*AED\s*[\d.,]+\s*[MK]?/)||[''])[0];
    return (t+(g?' · guide '+g:'')).slice(0,240);
  }
  function build(){
    var home=document.getElementById('home');
    if(!home||document.getElementById('leadbox'))return;
    var anchor=home.querySelector('a[href*="wa.me/"]');
    var after=anchor?(anchor.closest('.ctas')||anchor.parentElement):home.querySelector('.in')||home;
    var box=document.createElement('div');
    box.id='leadbox';
    box.style.cssText='margin:22px 0 8px;padding:22px;border:1px solid #c9a24b;border-radius:16px;background:rgba(201,162,75,.08);max-width:640px';
    box.innerHTML=
      '<p style="margin:0 0 4px;font:700 19px/1.3 Manrope,Inter,sans-serif;color:#f4f1ea">Want the exact price for your home?</p>'+
      '<p style="margin:0 0 14px;color:#c9d3e3;font-size:15px">Leave your WhatsApp number. I will send you the registered sales that match your layout, plot and floor, and what I think it sells for today. Free, no obligation.</p>'+
      '<form novalidate style="display:grid;gap:10px">'+
      '<input name="n" autocomplete="name" maxlength="80" placeholder="Your name" required style="padding:12px 14px;border-radius:10px;border:1px solid #33496d;background:#0f1c33;color:#f4f1ea;font-size:16px">'+
      '<input name="w" type="tel" autocomplete="tel" maxlength="24" placeholder="WhatsApp number, e.g. +971 50 123 4567" required style="padding:12px 14px;border-radius:10px;border:1px solid #33496d;background:#0f1c33;color:#f4f1ea;font-size:16px">'+
      '<input name="h" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px">'+
      '<label style="display:flex;gap:10px;align-items:flex-start;color:#c9d3e3;font-size:14px;line-height:1.45"><input name="c" type="checkbox" style="margin-top:3px;width:18px;height:18px;flex:none">'+
      '<span>I agree that Talha Shah (Barika Real Estate) may contact me on WhatsApp about my property. <a href="/privacy/" style="color:#e6c877">Privacy</a></span></label>'+
      '<button type="submit" style="justify-self:start;padding:13px 24px;border-radius:999px;border:0;background:#c9a24b;color:#0b1424;font:700 16px Inter,sans-serif;cursor:pointer">Get my exact price</button>'+
      '<p class="msg" role="status" style="margin:0;font-size:15px;min-height:1px"></p></form>';
    after.parentNode.insertBefore(box,after.nextSibling);
    var f=box.querySelector('form'),msg=box.querySelector('.msg'),btn=f.querySelector('button');
    function say(t,ok){msg.textContent=t;msg.style.color=ok?'#7fd6a5':'#ffb4a8'}
    f.addEventListener('submit',function(ev){
      ev.preventDefault();
      if(!f.n.value.trim())return say('Please write your name.');
      if(f.w.value.replace(/\D/g,'').length<9)return say('Please enter your WhatsApp number with the country code.');
      if(!f.c.checked)return say('Please tick the box so I may contact you on WhatsApp.');
      btn.disabled=true;btn.textContent='Sending…';
      fetch(API,{method:'POST',headers:{'Content-Type':'text/plain'},body:JSON.stringify({
        v:'cv1',n:f.n.value,w:f.w.value,c:true,h:f.h.value,p:location.pathname,x:ctx(home),t:Date.now()-started})})
      .then(function(r){return r.json()})
      .then(function(j){
        if(j&&j.ok){f.innerHTML='<p style="margin:0;color:#f4f1ea;font-size:16px"><b>Thank you.</b> I will message you on WhatsApp soon, usually the same day. Talha</p>';}
        else{say((j&&j.msg)||'Something went wrong. Please message me on WhatsApp: +971 55 612 3307.');btn.disabled=false;btn.textContent='Get my exact price';}
      })
      .catch(function(){say('Something went wrong. Please message me on WhatsApp: +971 55 612 3307.');btn.disabled=false;btn.textContent='Get my exact price';});
    });
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',build);else build();
})();
