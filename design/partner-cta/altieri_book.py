"""Booking funnel mock-up for the Altieri sponsor preview: the page every Altieri CTA on the guides opens.

The only thing to do on the page is fill in the form, in Odoo's own order: people first (open times depend on the
group size), then day, time, email. On submit we keep a copy of the booking choice (Netlify form "altieri-booking")
and send the traveller to Altieri's own booking engine (Odoo 17 Appointments) on its Details step, with date, time
and people already filled in:
  https://www.altiericoffee.com/appointment/1/info?date_time=2026-12-12+10%3A00%3A00&duration=1.5&available_resource_ids=%5B3%5D&resource_selected_id=3&asked_capacity=2
resource_selected_id=3 is required (found 2026-12-09): it is what Altieri's own calendar adds when a time is clicked
(their frontend JS sets resource_selected_id, available_resource_ids, asked_capacity). Without it Odoo shows a generic
"COFFEE EXPERIENCES" form that skips the tour's own questions ("Cantidad de personas adultas *", "...menores de edad")
and the "Your choice: Geney Boy Deluxe, 2:30 Hrs, $70" panel.
All five tours share that one calendar, so Odoo books every tour as a 1.5 h block (its single setting); the tour itself
is chosen by the resource. There they type their name, email, phone and the adults/minors split (none of it can be
prefilled from the URL; tested 2026-12-08/09) and pay.
Odoo always reads that time as Panama time (tested with a Europe/Madrid tz cookie, 2026-12-09).

Open times are LIVE: the page asks /api/altieri-slots (netlify/functions/altieri-slots.mjs), which reads Altieri's
calendar for 1..5 people and works out the seats left per slot. Locally, scripts/serve_preview.py runs that function.
If it fails, the page says so and links to Altieri's own calendar instead of showing guessed times.

Writes:
  public/book/altieri.html         (EN)
  public/es/reservar/altieri.html  (ES)
Run: python3 design/partner-cta/altieri_book.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "public"
API = "/api/altieri-slots"
ODOO_INFO = "https://www.altiericoffee.com/appointment/1/info?"
ODOO_CAL = "https://www.altiericoffee.com/appointment/1?resource_selected_id=3"
RESOURCE = 3  # "Geney Boy Deluxe" inside Altieri's one "COFFEE EXPERIENCES" calendar (1 El Paseito, 2 Geney Boy, 4 Mima's Table, 5 The Shortcut)
IMG = "/images/partners/altieri"  # webp copies; *.jpg under public/images is gitignored
PRICE = 70
BOOKED_FIELDS = ("result", "email", "slot", "people", "seats_before", "seats_after", "minutes", "lang", "page")  # same names as altieri-check-background.mjs sends

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;600;700&family=Outfit:wght@300;400;500;600;700&display=swap">')
ARROW = '<i><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></i>'
CHEV_L = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CHEV_R = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


T = {
    "en": dict(
        lang="en", file="book/altieri.html", back_href="/articles/boquete",
        title="Book the Altieri coffee tour | Panamá Spot",
        back="Back to the guide",
        h1="Book your coffee tour at Altieri Coffee Farm.",
        sub="Tell us how many of you are coming, then pick a day and a time. You finish on Altieri’s site and pay there.",
        art_name="Geney Boy Deluxe",
        art_meta=["$70 per person", "2:30 hrs", "Geisha tasting included"],
        s1="How many people?", s2="Pick a day", s3="Pick a time", s4="Your email",
        per="$70 per person · up to 5 per tour",
        loading="Checking open times on Altieri’s calendar…",
        live="Live from Altieri’s calendar. Greyed-out days are closed or full for your group.",
        fail="We couldn’t load Altieri’s open times right now.", fail_link="Book on Altieri’s calendar →",
        none="No open times for {n} people right now. Try a smaller group.",
        pick_day_first="Pick a day first.",
        left="{n} spots left", left1="1 spot left", only="Only {n} spots left", only1="Only 1 spot left",
        person="person", people="people",
        email_ph="you@email.com",
        sum_empty="pick a day and a time",
        btn="Book your tour",
        next="Next, on altiericoffee.com: add your name, phone and how many are adults, then pay.",
        share="Booked direct with the farm. We share your booking details with Altieri Coffee Farm.",
        err_day="Pick a day.", err_time="Pick a time.", err_email="Add a valid email.",
        foot="Booking for Altieri Specialty Coffee, a partner of Panamá Spot.",
        rt_count="{n} reviews", rv_label="What visitors say", rv_src_g="Google", rv_tr="Translated from Spanish",
        week_start=0, locale="en-US",
    ),
    "es": dict(
        lang="es", file="es/reservar/altieri.html", back_href="/es/articles/boquete",
        title="Reserva el tour de café en la Finca Altieri | Panamá Spot",
        back="Volver a la guía",
        h1="Reserva tu tour de café en la Finca Altieri.",
        sub="Dinos cuántos van y elige el día y la hora. Terminas en la web de Altieri y pagas ahí.",
        art_name="Geney Boy Deluxe",
        art_meta=["$70 por persona", "2:30 h", "Cata de Geisha incluida"],
        s1="¿Cuántos van?", s2="Elige el día", s3="Elige la hora", s4="Tu correo",
        per="$70 por persona · máximo 5 por tour",
        loading="Consultando los horarios en el calendario de Altieri…",
        live="En vivo desde el calendario de Altieri. Los días en gris están cerrados o llenos para tu grupo.",
        fail="No pudimos cargar los horarios de Altieri ahora mismo.", fail_link="Reservar en el calendario de Altieri →",
        none="No hay horarios para {n} personas ahora mismo. Prueba con un grupo más pequeño.",
        pick_day_first="Primero elige un día.",
        left="Quedan {n} cupos", left1="Queda 1 cupo", only="Solo quedan {n} cupos", only1="Solo queda 1 cupo",
        person="persona", people="personas",
        email_ph="tu@correo.com",
        sum_empty="elige el día y la hora",
        btn="Reserva tu tour",
        next="Luego, en altiericoffee.com (en inglés): agregas tu nombre, teléfono y cuántos son adultos, y pagas.",
        share="Reservas directo con la finca. Compartimos los datos de tu reserva con la Finca Altieri.",
        err_day="Elige un día.", err_time="Elige una hora.", err_email="Agrega un correo válido.",
        foot="Reserva para Altieri Specialty Coffee, socio de Panamá Spot.",
        rt_count="{n} reseñas", rv_label="Lo que dicen los visitantes", rv_src_g="Google", rv_tr="",
        week_start=1, locale="es-PA",
    ),
}

CSS = """<style>
/* same page-to-page fade as the guides; without it Chrome aborts the guide's transition and logs an error */
@view-transition { navigation: auto; }
:root{--star:#f8ca55;--ink:#171717;--brown:#825A24;--brown-d:#6a4819;--gold:#dcb36a;--tan:#f5eee3;--tan-d:#eadfcd;--line:#e4dacb;--mute:#7c7468}
*{box-sizing:border-box}
html,body{margin:0}
body{font:400 16px/1.5 Outfit,system-ui,sans-serif;color:var(--ink);background:#fff;-webkit-font-smoothing:antialiased}
button,input{font:inherit;color:inherit}
.bk{display:grid;grid-template-columns:minmax(0,.92fr) minmax(0,1.08fr);min-height:100vh}
/* left: their photos, logo and the tour in one line */
.bk-art{position:sticky;top:0;height:100vh;padding:14px}
.bk-ph{position:relative;height:100%;border-radius:28px;overflow:hidden;background:#3a2710}
.bk-ph img.s{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transform:scale(1.04);transition:opacity 1.4s ease,transform 7s ease}
.bk-ph img.s.on{opacity:1;transform:scale(1)}
.bk-ph::after{content:"";position:absolute;inset:0;background:linear-gradient(to top,rgba(40,25,8,.92) 0%,rgba(52,33,10,.55) 36%,rgba(0,0,0,0) 62%),linear-gradient(to bottom,rgba(0,0,0,.35),rgba(0,0,0,0) 22%)}
.bk-logo{position:absolute;z-index:2;top:30px;left:32px;width:148px;height:auto}
.bk-tour{position:absolute;z-index:2;left:28px;right:24px;bottom:30px;color:#fff}
.bk-tour b{display:block;font:700 30px/1.1 "Noto Sans JP",sans-serif;letter-spacing:-.01em;margin-bottom:14px}
.bk-tour ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:6px}
.bk-tour li{font:500 13px/1 Outfit,sans-serif;padding:8px 12px;white-space:nowrap;border-radius:999px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.24);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px)}
/* right: title, one line, the form */
.bk-main{padding:34px clamp(24px,5vw,72px) 40px;display:flex;flex-direction:column}
.bk-in{width:100%;max-width:540px;margin:0 auto;flex:1;min-width:0}
.bk-main{min-width:0}
.bk-back{display:flex;width:max-content;align-items:center;gap:6px;color:var(--mute);text-decoration:none;font-size:14.5px;padding:11px 0;margin:-11px 0 15px}
.bk-back svg{width:16px;height:16px}
.bk-back:hover{color:var(--ink)}
h1{font:700 clamp(28px,3vw,38px)/1.12 "Noto Sans JP",sans-serif;letter-spacing:-.015em;margin:0 0 12px}
.bk-sub{font-size:17.5px;line-height:1.5;color:#4c463e;margin:0 0 30px}
.st{padding:22px 0;border-top:1px solid var(--line)}
.st-h{display:flex;align-items:center;gap:12px;margin:0 0 16px;font:600 17px/1.2 Outfit,sans-serif}
.st-h .n{width:28px;height:28px;border-radius:50%;display:grid;place-items:center;background:#ece7df;color:#8b8378;font:700 13.5px/1 Outfit,sans-serif;transition:background .25s,color .25s}
.st.ok .st-h .n{background:var(--brown);color:#fff}
.st-h .err{margin-left:auto;font:500 13.5px/1.2 Outfit,sans-serif;color:#b3261e;display:none}
.st.bad .st-h .err{display:block}
/* calendar */
.cal-top{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px}
.cal-m{font:600 16px/1 "Noto Sans JP",sans-serif}
.cal-nav{display:flex;gap:6px}
.cal-nav button{width:36px;height:36px;border-radius:50%;border:1px solid var(--line);background:#fff;display:grid;place-items:center;cursor:pointer}
.cal-nav button svg{width:16px;height:16px}
.cal-nav button:disabled{opacity:.35;cursor:default}
.cal-nav button:not(:disabled):hover{border-color:var(--brown);color:var(--brown)}
.cal{display:grid;grid-template-columns:repeat(7,1fr);gap:5px}
.cal .wd{font:500 12px/1 Outfit,sans-serif;color:var(--mute);text-align:center;padding:6px 0 4px}
.cal button{height:46px;border:0;border-radius:12px;background:var(--tan);font:500 15px/1 Outfit,sans-serif;cursor:pointer;transition:background .15s,color .15s,box-shadow .15s}
.cal button:hover{box-shadow:inset 0 0 0 1.5px var(--brown)}
.cal button[aria-pressed="true"]{background:var(--brown);color:#fff;box-shadow:0 8px 18px -10px rgba(90,58,18,.9)}
.cal button:disabled{background:none;color:#c9c2b8;cursor:default;box-shadow:none}
.cal-note{display:flex;align-items:center;gap:8px;font-size:13px;color:var(--mute);margin:10px 0 0}
.cal-note .live{width:8px;height:8px;border-radius:50%;background:#3d9a5b;flex:none;box-shadow:0 0 0 3px rgba(61,154,91,.18)}
.cal.loading button{background:var(--tan);animation:pulse 1.2s ease-in-out infinite;cursor:default;color:transparent}
@keyframes pulse{50%{opacity:.45}}
.cal-msg{font-size:15px;line-height:1.45;margin:0;padding:16px 18px;border-radius:16px;background:var(--tan)}
.cal-msg a{display:inline-flex;margin-top:10px;color:var(--brown);font-weight:600}
/* times */
.times{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.times button{border:1.5px solid var(--line);background:#fff;border-radius:16px;padding:15px 16px;text-align:left;cursor:pointer;transition:border-color .15s,background .15s}
.times button b{display:block;font:600 18px/1.1 Outfit,sans-serif}
.times button span{display:block;font-size:13px;color:var(--mute);margin-top:5px}
.times button:not(:disabled):hover{border-color:var(--brown)}
.times button:disabled{background:#faf8f5;color:#b3aba0;cursor:default}
.times button:disabled span{color:#b3aba0}
.times button[aria-pressed="true"]{border-color:var(--brown);background:var(--tan)}
.times button[aria-pressed="true"] span.low{color:var(--brown)}
.times-empty{font-size:15px;color:var(--mute);margin:0;padding:14px 16px;border:1.5px dashed var(--line);border-radius:16px}
/* people */
.ppl{display:flex;align-items:center;gap:16px}
.step{display:flex;align-items:center;border:1.5px solid var(--line);border-radius:999px;padding:4px}
.step button{width:42px;height:42px;border-radius:50%;border:0;background:var(--tan);font:500 22px/1 Outfit,sans-serif;cursor:pointer;display:grid;place-items:center}
.step button:disabled{opacity:.35;cursor:default}
.step output{min-width:92px;text-align:center;font:600 17px/1 Outfit,sans-serif}
.ppl small{font-size:14px;color:var(--mute)}
/* email */
.em input{width:100%;height:54px;border:1.5px solid var(--line);border-radius:14px;padding:0 18px;font-size:16.5px;background:#fff;outline:none;transition:border-color .15s,box-shadow .15s}
.em input:focus{border-color:var(--brown);box-shadow:0 0 0 4px rgba(130,90,36,.12)}
.em small{display:block;font-size:13.5px;color:var(--mute);margin-top:9px}
/* summary + submit */
.sum{display:flex;align-items:center;justify-content:space-between;gap:16px;background:var(--tan);border-radius:16px;padding:15px 18px;margin:8px 0 16px;font-size:15.5px}
.sum span{color:#4c463e}
.sum b{font:700 20px/1 "Noto Sans JP",sans-serif;white-space:nowrap}
.go{width:100%;display:flex;align-items:center;justify-content:space-between;gap:12px;border:0;cursor:pointer;background:var(--brown);color:#fff;font:700 17px/1 Outfit,sans-serif;padding:9px 9px 9px 26px;border-radius:999px;box-shadow:0 12px 26px -14px rgba(90,58,18,.9);transition:background .15s}
.go i{width:42px;height:42px;border-radius:50%;background:rgba(255,255,255,.2);display:grid;place-items:center;transition:transform .2s}
.go i svg{width:19px;height:19px}
.go:hover{background:var(--brown-d)}
.go:hover i{transform:translateX(3px)}
.go[aria-busy="true"],.go:disabled{opacity:.6;pointer-events:none}
.next{font-size:14px;color:#4c463e;text-align:center;margin:12px 0 0}
.share{font-size:12.5px;color:var(--mute);text-align:center;margin:6px 0 0}
.foot{margin:22px 0 0;font-size:12.5px;color:#a39b8f;text-align:center}
.hp{position:absolute;left:-9999px}
/* rating pill above the title (no logos) */
.bk-tour li.rt{display:flex;align-items:center;gap:6px}
.bk-tour li.rt b{display:inline;font:700 13px/1 Outfit,sans-serif;margin:0;letter-spacing:0}
.bk-tour li.rt span{opacity:.9}
.st5{display:inline-flex;gap:1px}
.st5 i{width:12px;height:12px;color:rgba(255,255,255,.25);position:relative;display:block}
.st5 i svg{width:100%;height:100%;fill:currentColor;display:block}
.st5 i.on{color:var(--star)}
.st5 i.pt svg+svg{position:absolute;inset:0;color:var(--star);clip-path:inset(0 calc(100% - var(--p)) 0 0)}
/* review slider under the button: small, tan cards, more per screen */
.rv{margin:26px 0 0}
.rv-w{overflow:hidden;margin:0 -24px;padding:6px 0 18px;-webkit-mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent);mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent)}
.rv-tr{display:flex;width:max-content;animation:rv calc(var(--n) * 6s) linear infinite}
.rv-tr:hover,.rv-tr:focus-within{animation-play-state:paused}
.rv-dup{display:flex}
@keyframes rv{to{transform:translateX(-50%)}}
.rv-c{width:214px;flex:none;margin-right:10px;align-self:flex-start;background:#fff;box-shadow:0 3px 10px -4px rgba(130,90,36,.16),0 1px 2px rgba(130,90,36,.06);border-radius:14px;padding:12px 12px 11px;cursor:pointer}
.rv-c header{display:flex;align-items:center;gap:8px}
.rv-c .av{width:26px;height:26px;border-radius:50%;object-fit:cover;flex:none;background:var(--tan-d)}
.rv-c header span{min-width:0}
.rv-c header b{display:block;font:600 13px/1.2 Outfit,sans-serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rv-c header small{display:block;font-size:11px;color:var(--mute);margin-top:1px}
.rv-m{display:flex;align-items:center;gap:6px;margin:8px 0 6px}
.rv-m .st5 i{width:11px;height:11px;color:#ece4d7}
.rv-m .st5 i.on{color:var(--star)}
.rv-m small{font-size:11px;color:var(--mute)}
.rv-t{font-size:12.5px;line-height:1.45;color:#2e2a25;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
.rv-t p{margin:0 0 4px}
.rv-t strong{font-weight:700;color:var(--ink)}
.rv-c.open .rv-t{-webkit-line-clamp:unset;display:block}
.rv-c .tr{display:block;font-size:10.5px;color:#a39b8f;margin-top:3px;font-style:italic}
.rv-p{display:flex;gap:4px;margin-top:8px}
.rv-p img{width:44px;height:44px;border-radius:8px;object-fit:cover}
@media (prefers-reduced-motion:reduce){.cal.loading button{animation:none}.rv-tr{animation:none}.rv-w{overflow-x:auto}.rv-dup{display:none}}
@media (min-width:901px) and (max-width:1420px){.bk-tour{left:22px;right:18px}.bk-tour li{font-size:12px;padding:7px 10px}.bk-tour li.rt b{font-size:12px}.bk-tour ul{gap:5px}.bk-tour li .st5 i{width:10px;height:10px}}
@media (max-width:900px){
  .bk{grid-template-columns:minmax(0,1fr)}
  .rv-w{margin:0 -20px}
  .rv-c{width:270px}
  .bk-art{position:relative;height:auto;padding:10px 10px 0}
  .bk-ph{height:230px;border-radius:22px}
  .bk-logo{top:16px;left:20px;width:82px}
  .bk-tour{left:20px;right:20px;bottom:18px}
  .bk-tour b{font-size:22px;margin-bottom:10px}
  .bk-tour li{font-size:12.5px;padding:7px 11px}
  .bk-tour li:nth-child(2),.bk-tour li:nth-child(3){display:none}  /* phones: rating + price */
  .bk-tour li.rt b{font-size:12.5px}
  .bk-main{padding:20px 20px 30px}
  .bk-back{margin-bottom:7px}
  .bk-sub{font-size:16.5px;margin-bottom:20px}
  .cal{gap:4px}
  .cal button{height:42px;border-radius:10px;font-size:14.5px}
}
@media (prefers-reduced-motion:reduce){.bk-ph img.s{transition:none;transform:none}}
</style>"""

JS = r"""<script>(function(){
var C=window.ALT_COPY,PRICE=__PRICE__,API='__API__',ODOO='__ODOO__',CAL='__CAL__';
var f=document.getElementById('bk'),st=function(n){return f.querySelector('.st[data-s="'+n+'"]')};
var DAYS=null,MAXP=5,sel={n:2,day:null,k:null},months=[],mi=0;
var cal=f.querySelector('.cal'),mt=f.querySelector('.cal-m'),pv=f.querySelector('.cal-p'),nx=f.querySelector('.cal-n'),note=f.querySelector('.cal-note'),
    tw=f.querySelector('.times-w'),out=f.querySelector('.step output'),mn=f.querySelector('.step .m'),pl=f.querySelector('.step .p'),
    em=f.querySelector('input[type=email]'),sm=f.querySelector('.sum span'),tot=f.querySelector('.sum b'),go=f.querySelector('.go');
function cap1(x){return x.charAt(0).toUpperCase()+x.slice(1)}
function fmt(d,o){o.timeZone='UTC';return new Intl.DateTimeFormat(C.locale,o).format(new Date(d+'T12:00:00Z'))}
function hr(s){var p=s.t.split(' ')[1].split(':');return new Intl.DateTimeFormat(C.locale,{hour:'numeric',minute:'2-digit',timeZone:'UTC'}).format(new Date(Date.UTC(2026,0,1,+p[0],+p[1])))}
function ppl(n){return n+' '+(n===1?C.person:C.people)}
function fits(d){return !!(DAYS&&DAYS[d]&&DAYS[d].some(function(s){return s.seats>=sel.n}))}
function slot(){return sel.day&&sel.k!==null?DAYS[sel.day][sel.k]:null}
function mark(n,ok){var s=st(n);s.classList.toggle('ok',ok);if(ok)s.classList.remove('bad')}
/* 1. people: open times depend on it, so it comes first */
function drawPpl(){out.textContent=ppl(sel.n);mn.disabled=sel.n<=1;pl.disabled=sel.n>=MAXP}
function setN(n){sel.n=n;
  if(sel.day&&!fits(sel.day)){sel.day=null;sel.k=null}
  if(slot()&&slot().seats<sel.n)sel.k=null;
  if(!sel.day&&DAYS){var first=Object.keys(DAYS).sort().filter(fits)[0];if(first)mi=Math.max(0,months.indexOf(first.slice(0,7)))}
  drawPpl();drawCal();drawTimes();upd()}
mn.onclick=function(){if(sel.n>1)setN(sel.n-1)};pl.onclick=function(){if(sel.n<MAXP)setN(sel.n+1)};
/* 2. day */
function drawCal(){
  if(!DAYS)return;
  var m=months[mi];
  if(!m){cal.innerHTML='';mt.textContent='';note.innerHTML='<p class="cal-msg">'+C.none.replace('{n}',sel.n)+'</p>';return}
  mt.textContent=cap1(fmt(m+'-01',{month:'long',year:'numeric'}).replace(' de ',' '));
  pv.disabled=mi===0;nx.disabled=mi===months.length-1;
  var h='',ws=C.week_start,any=Object.keys(DAYS).some(fits);
  for(var k=0;k<7;k++)h+='<span class="wd">'+cap1(fmt('2026-11-0'+(1+(k+ws)%7),{weekday:'short'}).replace('.',''))+'</span>';
  var y=+m.slice(0,4),mo=+m.slice(5,7),first=new Date(Date.UTC(y,mo-1,1)).getUTCDay(),len=new Date(Date.UTC(y,mo,0)).getUTCDate();
  for(var b=0;b<(first-ws+7)%7;b++)h+='<span></span>';
  for(var i=1;i<=len;i++){var d=m+'-'+String(i).padStart(2,'0');
    h+='<button type="button" data-d="'+d+'"'+(fits(d)?'':' disabled')+' aria-pressed="'+(sel.day===d)+'" aria-label="'+fmt(d,{weekday:'long',day:'numeric',month:'long'})+'">'+i+'</button>'}
  cal.innerHTML=h;
  note.innerHTML=any?'<span class="live"></span>'+C.live:'<span class="cal-msg">'+C.none.replace('{n}',sel.n)+'</span>'}
pv.onclick=function(){mi--;drawCal()};nx.onclick=function(){mi++;drawCal()};
cal.onclick=function(e){var b=e.target.closest('button[data-d]');if(!b||b.disabled||!DAYS)return;
  sel.day=b.dataset.d;sel.k=null;
  var fit=DAYS[sel.day].map(function(s,k){return s.seats>=sel.n?k:-1}).filter(function(k){return k>=0});
  if(fit.length===1)sel.k=fit[0]; /* only one time fits: pick it */
  drawCal();drawTimes();mark(2,true);upd()};
/* 3. time: every time of the day; the ones without room for the group are greyed with the seats left */
function drawTimes(){
  mark(3,!!slot());
  if(!sel.day){tw.innerHTML='<p class="times-empty">'+C.pick_day_first+'</p>';return}
  var h='<div class="times">';
  DAYS[sel.day].forEach(function(s,k){var ok=s.seats>=sel.n,low=s.seats<MAXP,
      txt=!ok?(s.seats===1?C.only1:C.only.replace('{n}',s.seats)):low?(s.seats===1?C.left1:C.left.replace('{n}',s.seats)):'';
    h+='<button type="button" data-k="'+k+'"'+(ok?'':' disabled')+' aria-pressed="'+(sel.k===k)+'"><b>'+hr(s)+'</b>'+(txt?'<span class="low">'+txt+'</span>':'')+'</button>'});
  tw.innerHTML=h+'</div>'}
tw.onclick=function(e){var b=e.target.closest('button[data-k]');if(!b||b.disabled)return;sel.k=+b.dataset.k;drawTimes();upd()};
/* 4. email */
function emailOk(){return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(em.value.trim())}
em.oninput=function(){mark(4,emailOk())};
function upd(){mark(2,!!sel.day);var s=slot();
  sm.textContent=ppl(sel.n)+' · '+(s?fmt(sel.day,{weekday:'short',month:'short',day:'numeric'})+' · '+hr(s):C.sum_empty);
  tot.textContent='$'+PRICE*sel.n}
/* load the live open times */
function fail(){cal.innerHTML='';cal.classList.remove('loading');mt.textContent='';pv.disabled=nx.disabled=true;
  note.innerHTML='<span class="cal-msg">'+C.fail+'<br><a href="'+CAL+'&asked_capacity='+sel.n+'" rel="sponsored">'+C.fail_link+'</a></span>';
  tw.innerHTML='';go.disabled=true}
(function skeleton(){var h='';for(var i=0;i<35;i++)h+='<button type="button" disabled tabindex="-1">·</button>';cal.innerHTML=h;cal.classList.add('loading');note.textContent=C.loading;pv.disabled=nx.disabled=true})();
fetch(API,{cache:'no-store'}).then(function(r){if(!r.ok)throw r.status;return r.json()}).then(function(j){
  if(!j||!j.days||!Object.keys(j.days).length)throw 'empty';
  DAYS=j.days;MAXP=j.max||5;cal.classList.remove('loading');
  Object.keys(DAYS).sort().forEach(function(d){var m=d.slice(0,7);if(months.indexOf(m)<0)months.push(m)});
  setN(Math.min(sel.n,MAXP))}).catch(fail);
/* submit: keep a copy of the choice, then hand off to Altieri's Details step */
f.onsubmit=function(e){e.preventDefault();if(!DAYS||go.getAttribute('aria-busy')==='true')return;
  var bad=[];if(!sel.day)bad.push(2);else if(!slot())bad.push(3);if(!emailOk())bad.push(4);
  [2,3,4].forEach(function(n){st(n).classList.toggle('bad',bad.indexOf(n)>=0)});
  if(bad.length){st(bad[0]).scrollIntoView({behavior:'smooth',block:'center'});if(bad[0]===4)em.focus();return}
  var s=slot(),url=ODOO+s.q+'&resource_selected_id=__RES__&asked_capacity='+sel.n;
  var d={'form-name':'altieri-booking',people:sel.n,date:sel.day,time:hr(s),slot:s.t,total:'$'+PRICE*sel.n,email:em.value.trim(),
         lang:document.documentElement.lang,page:document.referrer.indexOf(location.origin+'/')===0?document.referrer.slice(location.origin.length):'','bot-field':f.querySelector('[name=bot-field]').value};
  Object.keys(d).forEach(function(k){var i=f.querySelector('input[type=hidden][name="'+k+'"]');if(i)i.value=d[k]});
  go.setAttribute('aria-busy','true');
  if(typeof gtag==='function')gtag('event','altieri_book_click',{people:sel.n,tour_date:sel.day,guide:d.page,page_lang:d.lang,transport_type:'beacon'});
  /* asks our server to look at this slot again 5 and 14 minutes from now (netlify/functions/altieri-check-background.mjs) */
  if(!d['bot-field']&&navigator.sendBeacon)navigator.sendBeacon('/api/altieri-check',new Blob([JSON.stringify({slot:s.t,people:sel.n,email:d.email,page:d.page,lang:d.lang})],{type:'application/json'}));
  var done=false,leave=function(){if(!done){done=true;location.href=url}};
  setTimeout(leave,1500);
  fetch('/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams(d).toString()}).then(leave,leave)};
/* reviews: tap a card to read all of it */
document.querySelectorAll('.rv-c').forEach(function(c){c.onclick=function(){c.classList.toggle('open')}});
/* photos */
var im=document.querySelectorAll('.bk-ph img.s'),pi=0;
if(!matchMedia('(prefers-reduced-motion: reduce)').matches&&im.length>1)setInterval(function(){im[pi].classList.remove('on');pi=(pi+1)%im.length;im[pi].classList.add('on')},6000);
/* back link: return to the guide they came from (same site only); kept out of an inline onclick, which Netlify's link rewrite mangled */
document.querySelector('.bk-back').addEventListener('click',function(e){if(document.referrer.indexOf(location.origin+'/')===0&&history.length>1){e.preventDefault();history.back()}});
/* coming back from Altieri with the Back button: the page is restored as it was left, so wake the button up again */
window.addEventListener('pageshow',function(){go.removeAttribute('aria-busy')});
drawPpl();mark(1,true);upd();
})();</script>"""

# Reviews: real, word for word, read 2026-12-09 from Google Maps ("Altieri Specialty Coffee", Los Naranjos: 4.6 from 467
# reviews). Tripadvisor dropped (the user, 2026-12-09): it only has the café at 3.0 from 3 reviews. Picked for the guided tour / tasting / farm; left out: other tours (El Paseito, the $30 tour), the self-guided walk,
# anything negative. Spanish reviews: the original text on the ES page, Google's own English translation
# (marked as such) on the EN page. Photos and avatars in public/images/partners/altieri/reviews/. The user decided to launch with these copies (2026-12-15).
# LIVE: show Google reviews through Google's Places API (with Google's attribution) rather than copies.
RATING = dict(score="4.6", count=467)
RV = "/images/partners/altieri/reviews"
REVIEWS = [
    dict(name="Begum Korkmaz", meta="7 reviews", av="begum-korkmaz", src="google", date=("a year ago", "hace un año"), photos=2,
         en="We had an incredible tour at Altieri Café with Leticia! She is extremely knowledgeable, passionate, and super friendly, making the experience both educational and enjoyable.\nThank you Leticia!"),
    dict(name="Santiago", meta="Local Guide · 123 reviews", av="santiago", src="google", date=("3 months ago", "hace 3 meses"), photos=0,
         es="Visitar Finca Altieri fue una excelente oportunidad para acercarme al mundo del café de especialidad y comprender todo lo que existe detrás de una taza de café de alta calidad.\n\nEl recorrido por la finca, la explicación sobre el proceso y, especialmente, la cata y el método de filtrado permiten apreciar el café desde una perspectiva completamente diferente, poniendo en juego los sentidos y prestando atención a detalles que normalmente pasan desapercibidos.\n\nTambién me gustó conocer la filosofía detrás del proyecto: una finca relativamente joven, con una clara vocación por producir un café de excelencia y con proyección internacional.\n\nMe llevo una experiencia muy enriquecedora y, sobre todo, una mayor valoración por el trabajo, el conocimiento y la dedicación que hay detrás de cada grano.\n\nMuy recomendable para quienes quieran conocer el café de especialidad desde su origen y no solamente disfrutarlo en la taza.",
         en="Visiting Finca Altieri was an excellent opportunity to delve into the world of specialty coffee and understand everything that goes into a high-quality cup.\n\nThe tour of the farm, the explanation of the process, and especially the tasting and the filtering method allowed me to appreciate coffee from a completely different perspective, engaging all my senses and paying attention to details that usually go unnoticed.\n\nI also enjoyed learning about the philosophy behind the project: a relatively young farm with a clear commitment to producing excellent coffee and an international outlook.\n\nI left with a very enriching experience and, above all, a greater appreciation for the work, knowledge, and dedication behind each bean.\n\nHighly recommended for those who want to learn about specialty coffee from its origin and not just enjoy it in the cup."),
    dict(name="Nerea García Garaizar", meta="Local Guide · 14 reviews", av="nerea-garca-garaizar", src="google", date=("2 years ago", "hace 2 años"), photos=0,
         es="Lugar precioso,\nLeticia nos explicó con mucha pasión la historia del café de especialidad en Panamá.\nDisfrutamos mucho de la cata con ella.\nSin duda lo recomiendo.\nLas instalaciones son una belleza",
         en="Beautiful place! Leticia passionately explained the history of specialty coffee in Panama. We thoroughly enjoyed the tasting with her. I definitely recommend it. The facilities are gorgeous."),
    dict(name="David Gálvez", meta="8 reviews", av="david-glvez", src="google", date=("2 years ago", "hace 2 años"), photos=3,
         es="Si van hacer el tour háganlo con Leticia!!! Espectacular todo! Súper recomendado 100000%",
         en="If you're going to do the tour, do it with Leticia!!! Everything was spectacular! Highly recommended 100000%"),
    dict(name="Carlos Garrido", meta="Local Guide · 55 reviews", av="carlos-garrido", src="google", date=("9 months ago", "hace 9 meses"), photos=0,
         es="Quieres aprender de café de especialidad? Es un excelente lugar para empezar. Tour completo y buenas catas guiadas.",
         en="Want to learn about specialty coffee? This is a great place to start. Comprehensive tour and excellent guided tastings."),
    dict(name="Richard Butler", meta="Local Guide · 195 reviews", av="richard-butler", src="google", date=("3 months ago", "hace 3 meses"), photos=3,
         en="Amazing location, great place as a first time Geisha taster to try Geisha. Knowledgeable staff, the farm is right under your nose as you enjoy the scenery."),
    dict(name="María Rodrigo Yanguas", meta="Local Guide · 34 reviews", av="mara-rodrigo-yanguas", src="google", date=("a year ago", "hace un año"), photos=0,
         es="¡Increíble tour pudimos disfrutar para conocer a fondo cómo se elaborara el café y genial degustación!!100% recomendado!",
         en="We had an amazing tour to learn all about how coffee is made and a fantastic tasting!! 100% recommended!"),
    dict(name="Earth Explorer", meta="Local Guide · 1,203 reviews", av="earth-explorer", src="google", date=("a month ago", "hace un mes"), photos=3,
         en="Absolutely fabulous coffee shop with an unbeatable ambiance set in the mountains with a river running by in Boquete.\n\nThey grow all of the coffee that they serve right here on the property. They have a wonderful geisha and much more.\n\nThere is a beautiful walking path that leads to the river where there are also some tables available. The view from there is just gorgeous."),
    dict(name="Daniela Piedrahita", meta="Local Guide · 62 reviews", av="daniela-piedrahita", src="google", date=("4 months ago", "hace 4 meses"), photos=3,
         en="This is a MUST. Perfect place to work at, the setting is just incredible. The property is beautiful, the farm is stunning, and they even have a few short, easy trails that are worth exploring. We tried the Geisha espresso, must-try while you’re in Boquete, but our favorite was the Cascara Geisha Tonic (we want to go back for this). The ice cream was also excellent."),
]
STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6.2 6.8.8-5 4.7 1.3 6.7L12 17.6 6 20.9l1.3-6.7-5-4.7 6.8-.8z"/></svg>'


def stars(fill=5.0):
    full = int(fill)
    part = round((fill - full) * 100)
    out = "".join(f'<i class="on">{STAR}</i>' for _ in range(full))
    if part:
        out += f'<i class="pt" style="--p:{part}%">{STAR}{STAR}</i>'
    out += "".join(f"<i>{STAR}</i>" for _ in range(5 - full - (1 if part else 0)))
    return f'<span class="st5">{out}</span>'


def rating_pill(t):
    """Google rating as one of the glass pills on the photo (no logo)."""
    return (f'<li class="rt">{stars(float(RATING["score"]))}<b>{RATING["score"]}</b>'
            f'<span>· {t["rt_count"].format(n=RATING["count"])}</span></li>')


def reviews(t):
    lang = t["lang"]
    cards = []
    for r in REVIEWS:
        if lang == "es" and "es" not in r:
            continue  # the ES page only shows reviews written in Spanish, word for word
        text = r["es"] if lang == "es" else r["en"]
        tr = lang == "en" and "es" in r
        text = re.sub(r"(Geney Boy Deluxe)", r"<strong>\1</strong>", text, flags=re.I)  # bold the tour's name wherever a review mentions it
        body = "".join(f"<p>{x}</p>" for x in text.split("\n") if x.strip())
        ph = "".join(f'<img src="{RV}/{r["av"]}-{i + 1}.webp" alt="" loading="lazy" decoding="async"/>' for i in range(r["photos"]))
        src = t["rv_src_g"]
        trn = f'<small class="tr">{t["rv_tr"]}</small>' if tr else ""
        meta = r["meta"].replace(" reviews", " reseñas").replace(" contributions", " contribuciones") if lang == "es" else r["meta"]
        cards.append(
            f'<article class="rv-c">'
            f'<header><img class="av" src="{RV}/{r["av"]}.webp" alt="" loading="lazy"/><span><b>{r["name"]}</b><small>{meta}</small></span></header>'
            f'<div class="rv-m">{stars(5)}<small>{r["date"][1 if lang == "es" else 0]} · {src}</small></div>'
            f'<div class="rv-t">{body}</div>'
            f'{trn}'
            f'{"<div class=\"rv-p\">" + ph + "</div>" if ph else ""}'
            f'</article>')
    track = "".join(cards)
    return (f'<section class="rv" aria-label="{t["rv_label"]}">'
            f'<div class="rv-w"><div class="rv-tr" style="--n:{len(cards)}">{track}<div class="rv-dup" aria-hidden="true">{track}</div></div></div></section>')



def page(t):
    copy = {k: t[k] for k in ("locale", "week_start", "pick_day_first", "left", "left1", "only", "only1", "person", "people", "sum_empty",
                              "loading", "live", "fail", "fail_link", "none")}
    photos = "".join(f'<img class="s{" on" if i == 0 else ""}" src="{IMG}/{p}" alt=""{"" if i == 0 else " loading=\"lazy\""}/>'
                     for i, p in enumerate(["cupping-table.webp", "plantation.webp", "hand-cherries.webp"]))
    # rating first, price last (the user swapped them 2026-12-09): rating · 2:30 · Geisha · $70
    meta = rating_pill(t) + "".join(f"<li>{x}</li>" for x in t["art_meta"][1:]) + f"<li>{t['art_meta'][0]}</li>"
    step = lambda n, h, body, err="": (f'<div class="st" data-s="{n}"><p class="st-h"><span class="n">{n}</span>{h}'
                                       f'{f"<span class=\"err\">{err}</span>" if err else ""}</p>{body}</div>')
    return f'''<!DOCTYPE html>
<html lang="{t["lang"]}">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<meta name="robots" content="noindex, nofollow"/>
<title>{t["title"]}</title>
<link href="/favicon.ico" rel="icon"/>
{FONTS}
{CSS}
</head>
<body>
<div class="bk">
  <aside class="bk-art" aria-hidden="true">
    <div class="bk-ph">
      {photos}
      <img class="bk-logo" src="{IMG}/logo-white.png" alt=""/>
      <div class="bk-tour"><b>{t["art_name"]}</b><ul>{meta}</ul></div>
    </div>
  </aside>
  <main class="bk-main">
    <div class="bk-in">
      <a class="bk-back" href="{t["back_href"]}">{CHEV_L}{t["back"]}</a>
      <h1>{t["h1"]}</h1>
      <p class="bk-sub">{t["sub"]}</p>
      <form id="bk" name="altieri-booking" method="POST" data-netlify="true" netlify-honeypot="bot-field" novalidate>
        <input type="hidden" name="form-name" value="altieri-booking"/>
        <!-- Netlify Forms only keeps fields that exist in this markup, so every field the script sends is declared here -->
        <input type="hidden" name="people"/><input type="hidden" name="date"/><input type="hidden" name="time"/><input type="hidden" name="slot"/><input type="hidden" name="total"/><input type="hidden" name="lang"/><input type="hidden" name="page"/>
        <p class="hp"><label>Leave empty <input name="bot-field"/></label></p>
        {step(1, t["s1"], f'<div class="ppl"><div class="step"><button type="button" class="m" aria-label="−">−</button><output aria-live="polite"></output><button type="button" class="p" aria-label="+">+</button></div><small>{t["per"]}</small></div>')}
        {step(2, t["s2"], f'<div class="cal-top"><span class="cal-m"></span><span class="cal-nav"><button type="button" class="cal-p" aria-label="‹">{CHEV_L}</button><button type="button" class="cal-n" aria-label="›">{CHEV_R}</button></span></div><div class="cal"></div><p class="cal-note" aria-live="polite"></p>', t["err_day"])}
        {step(3, t["s3"], '<div class="times-w"></div>', t["err_time"])}
        {step(4, t["s4"], f'<div class="em"><input type="email" name="email" autocomplete="email" inputmode="email" placeholder="{t["email_ph"]}" required/></div>', t["err_email"])}
        <div class="sum" aria-live="polite"><span></span><b></b></div>
        <button class="go" type="submit">{t["btn"]} {ARROW}</button>
        <p class="next">{t["next"]}</p>
      </form>
      <!-- never shown: tells Netlify Forms about the list that altieri-check-background.mjs writes its results to -->
      <form name="altieri-booked" method="POST" data-netlify="true" hidden><input type="hidden" name="form-name" value="altieri-booked"/>{"".join(f'<input name="{k}"/>' for k in BOOKED_FIELDS)}</form>
      {reviews(t)}
      <p class="foot">{t["foot"]}</p>
    </div>
  </main>
</div>
<script>window.ALT_COPY={json.dumps(copy, ensure_ascii=False)};</script>
{JS.replace("__ODOO__", ODOO_INFO).replace("__API__", API).replace("__CAL__", ODOO_CAL).replace("__PRICE__", str(PRICE)).replace("__RES__", str(RESOURCE))}
</body>
</html>
'''


if __name__ == "__main__":
    for t in T.values():
        p = OUT / t["file"]
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(page(t))
        print("http://localhost:8765/" + t["file"].removesuffix(".html"))
