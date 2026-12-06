#!/usr/bin/env python3
"""Panamá Spot Partners: preview builder, v5 (noindex, nothing live is touched).

Writes:
  public/css/partner-cta.css                      the four business callouts (banner, offer, rail, closer)
  public/preview/partner-callouts-casco.html      real Casco Viejo hotels guide with the callouts in place
  public/preview/partner-callouts-caldera.html    real Caldera guide, callouts swapped into the E-Valley slots
  public/preview/partners.html                    the partner funnel page

Copy and layout rules: see the owner's notes (memory: partner-funnel-copy-rules). Short, skimmable, no traffic
numbers shown, CTAs that say what happens ("Find out how", "Explore my options", "Learn how many bookings I can get").

OFFER RULES (owner, 2026-12-02): $500/month + 10% commission on bookings we bring. Do NOT promise: how bookings
are counted, partner limits per niche, contract length or cancellation, setup fees, call length. No newsletter.
The owner chose to state "we follow up until they book" (email follow-ups are planned from the start).

Faces in the message stickers are AI-generated (thispersondoesnotexist.com), so no real person is shown beside an
invented message. They live in public/preview/img/faces/.

Run: python3 scripts/partner_preview.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "public"
OUT = P / "preview"
OUT.mkdir(exist_ok=True)
PARTNERS = "/partners"   # live 2026-12-03
FACES = [f"/images/partners/face-{i}.jpg" for i in (1, 6, 4, 7, 5)]   # AI-generated faces (no real people)

ARROW = '<i><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></i>'
WA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2.2A9.8 9.8 0 0 0 3.6 17l-1.4 4.8 5-1.3A9.8 9.8 0 1 0 12 2.2Zm0 17.8a8 8 0 0 1-4.1-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8 8 0 1 1 12 20Zm4.4-6c-.2-.1-1.4-.7-1.7-.8-.2-.1-.4-.1-.5.1l-.8 1c-.1.2-.3.2-.5.1a6.6 6.6 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.1 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.5-.4h-.5a.9.9 0 0 0-.6.3 2.7 2.7 0 0 0-.9 2c0 1.2.9 2.3 1 2.5.1.2 1.7 2.6 4.2 3.7 1.6.7 2.2.7 3 .6.5-.1 1.4-.6 1.6-1.1.2-.6.2-1 .1-1.1l-.5-.5Z"/></svg>'

def ic(paths, sw=1.8):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'

I_EYE = '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12Z"/><circle cx="12" cy="12" r="3"/>'
I_CHAT = '<path d="M20 12a8 8 0 0 1-11.8 7L4 20l1.1-3.9A8 8 0 1 1 20 12Z"/><path d="M9 11h6M9 14h3.5"/>'
I_UP = '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>'
I_NUM = '<path d="M4 20V4M4 20h16"/><path d="M8.5 16v-4M13 16V9M17.5 16V6"/>'
I_LOOP = '<path d="M20 11a8 8 0 0 0-14.3-4.9L4 8"/><path d="M4 3v5h5"/><path d="M4 13a8 8 0 0 0 14.3 4.9L20 16"/><path d="M20 21v-5h-5"/>'
I_CLOCK = '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>'
I_GIFT = '<rect x="3.5" y="8.5" width="17" height="4" rx="1"/><path d="M5 12.5V20h14v-7.5M12 8.5V20M12 8.5S10.5 4 8 4.5 7.5 8.5 12 8.5ZM12 8.5S13.5 4 16 4.5s.5 4-4 4Z"/>'
I_STAR = '<path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.8l-5.2 2.8 1-5.8-4.3-4.1 5.9-.9Z"/>'
I_HAND = '<path d="M20 6 9 17l-5-5"/>'

BEN3 = [  # mid-article block (owner's wording)
    (I_EYE, "Boost your visibility immediately", "Your {who} on every guide, in English and Spanish."),
    (I_CHAT, "We send you clients directly and follow up until they book", "Travelers message you on WhatsApp or book on your site."),
    (I_UP, "Traffic multiplies every month", "New guides every month, and your listing goes on each one."),
]
TRUST3 = [(I_GIFT, "100% free"), (I_CLOCK, "In your inbox in minutes"), (I_HAND, "No commitment")]
CTA_NUM = "Learn how many bookings I can get"

# Every string the callouts, the partner page and its form script show, per language (Spanish added 2026-12-03).
# The Spanish is written for Panamanian business owners in the site's own "tú" voice, not translated line by line.
PARTNERS_URL = {"en": PARTNERS, "es": "/es/partners"}
L = {
 "en": dict(
  aria="For businesses: Panamá Spot Partners", pm="PANAMÁ SPOT · PARTNERS ·", spot_open="Spot open",
  here="Your business here", find_how="Find out how",
  banner_p1="Get found every day by travelers looking to book, right on the guides they read to decide.",
  banner_p2="We show you the numbers before you spend a dollar.",
  label="Panamá Spot Partners", offer_t="Get more bookings on autopilot",
  ben3=None,
  local_partner="Local partner", your_biz="Your business", wa_btn="Message on WhatsApp",
  rail_sub="Get found by travelers",
  closer_t='Find out how many bookings we can get you, <i>for free.</i>',
  get_head="In minutes, we email you:",
  get_items=["How many travelers read the guides in your sector", "How many of them could message you",
             "How many bookings that means for your business", "Get these numbers today"],
  cta=CTA_NUM, trust=[t for _, t in TRUST3],
  mail_to="To you · in minutes", mail_h="Your numbers",
  mail_rows=["Travelers reading your guides", "Could message you each month", "Bookings you could close", "Worth to you each month"],
  mail_f="Worked out for your business, free",
  # the partner page
  title="Panamá Spot Partners: see how many bookings we can get you",
  desc="Put your Panama business in front of travelers who are ready to book. See how many bookings Panamá Spot's guides could bring you, free and in minutes.",
  share_alt="Panama City's skyline at dusk, seen from the Cinta Costera",
  h1="Be the first business travelers find in Panama",
  stats=[("112K+", "monthly impressions"), ("+76%", "growth last month"), ("3,800+", "monthly visitors")],
  sub='Get found every day by travelers ready to book. <b>We bring them straight to you, and follow up until they book.</b>',
  band_alt="Panama City skyline seen from the Cinta Costera",
  form_h2='Find out how many bookings we can get you, <em class="rd">for <span class="nw">free<i class="dt"></i></span></em>',
  step1="Step 1 of 2", step2="Step 2 of 2", legend1="What do you run?",
  types=[("hotel", "Hotel or stay"), ("tours", "Tours & activities"), ("boat", "Boat charter"),
         ("trans", "Transport & flights"), ("re", "Real estate & residency"), ("other", "Other")],
  change="Change", other_l="What kind of business?", other_ph="Surf school",
  legend2="Where are your customers going?", legend2_s="Pick any",
  areas=[("pty", "Panama City"), ("boq", "Boquete"), ("ev", "El Valle"), ("bocas", "Bocas del Toro"),
         ("sb", "San Blas"), ("pac", "Pacific coast"), ("all", "All of Panama")],
  name_l="Your name", name_ph="Ana Pérez", biz_l="Business name", biz_ph="Selva Coffee Tours",
  email_l="Email", email_ph="ana@yourbusiness.com", bot="Leave this empty",
  done_h2='Your numbers are on the <span class="nw">way<i class="dt"></i></span>',
  done_p='Look out for an email to <b id="d-mail"></b> in the next few minutes. If the numbers make sense for you, reply and we\'ll set up a call.',
  ben=None,   # filled from PAGE_BEN below
  more="Learn more",
  foot="© 2026 Panamá Spot · Independent travel guides to Panama",
  foot_links=[("/about", "About"), ("/privacy", "Privacy"), ("/contact", "Contact")],
  js=dict(other="Tell us what kind of business you run.", areas="Pick where your customers go.", name="Add your name.",
          biz="Add your business name.", email="That email doesn't look right.", sending="Sending…",
          fail="That didn't go through. Try again in a moment."),
 ),
 "es": dict(
  aria="Para negocios: Panamá Spot Partners", pm="PANAMÁ SPOT · PARTNERS ·", spot_open="Cupo libre",
  here="Tu negocio aquí", find_how="Descubre cómo",
  banner_p1="Que te encuentren cada día los viajeros que están por reservar, en las mismas guías que leen para decidir.",
  banner_p2="Te mostramos los números antes de que gastes un dólar.",
  label="Panamá Spot Partners", offer_t="Más reservas, en automático",
  ben3=[("Visibilidad desde el día uno", "Tu negocio en todas las guías, en inglés y en español."),
        ("Te mandamos clientes y les damos seguimiento hasta que reservan", "Los viajeros te escriben por WhatsApp o reservan en tu web."),
        ("Tu tráfico se multiplica cada mes", "Las guías donde apareces crecen sin parar, y creamos nuevas pensadas para tu negocio.")],
  local_partner="Socio local", your_biz="Tu negocio", wa_btn="Escribir por WhatsApp",
  rail_sub="Que los viajeros te encuentren",
  closer_t='Descubre cuántas reservas podemos conseguirte, <i>gratis.</i>',
  get_head="En minutos te enviamos por correo:",
  get_items=["Cuántos viajeros leen las guías de tu sector", "Cuántos de ellos podrían escribirte",
             "Cuántas reservas significa eso para tu negocio", "Recibe estos números hoy"],
  cta="Ver cuántas reservas puedo conseguir", trust=["100% gratis", "En tu correo en minutos", "Sin compromiso"],
  mail_to="Para ti · en minutos", mail_h="Tus números",
  mail_rows=["Viajeros que leen tus guías", "Podrían escribirte cada mes", "Reservas que podrías cerrar", "Lo que vale para ti cada mes"],
  mail_f="Calculado para tu negocio, gratis",
  title="Panamá Spot Partners: descubre cuántas reservas podemos conseguirte",
  desc="Pon tu negocio frente a viajeros listos para reservar en Panamá. Descubre gratis y en minutos cuántas reservas pueden traerte las guías de Panamá Spot.",
  share_alt="Los edificios de la Ciudad de Panamá al atardecer, vistos desde la Cinta Costera",
  h1="Sé el primer negocio que los viajeros encuentran en Panamá",
  stats=[("112K+", "impresiones al mes"), ("+76%", "de crecimiento el mes pasado"), ("3,800+", "visitantes al mes")],
  sub='Aparece todos los días frente a viajeros listos para reservar. <b>Te los enviamos directo y les damos seguimiento hasta que reservan.</b>',
  band_alt="Los edificios de la Ciudad de Panamá vistos desde la Cinta Costera",
  form_h2='Descubre cuántas reservas podemos conseguirte, <em class="rd"><span class="nw">gratis<i class="dt"></i></span></em>',
  step1="Paso 1 de 2", step2="Paso 2 de 2", legend1="¿Cuál es tu negocio?",
  types=[("hotel", "Hotel u hospedaje"), ("tours", "Tours y actividades"), ("boat", "Botes y lanchas"),
         ("trans", "Transporte y vuelos"), ("re", "Bienes raíces y residencia"), ("other", "Otro")],
  change="Cambiar", other_l="¿Qué tipo de negocio?", other_ph="Escuela de surf",
  legend2="¿A dónde van tus clientes?", legend2_s="Elige varios",
  areas=[("pty", "Ciudad de Panamá"), ("boq", "Boquete"), ("ev", "El Valle"), ("bocas", "Bocas del Toro"),
         ("sb", "San Blas"), ("pac", "Playas del Pacífico"), ("all", "Todo Panamá")],
  name_l="Tu nombre", name_ph="Ana Pérez", biz_l="Nombre del negocio", biz_ph="Tours Selva Verde",
  email_l="Correo", email_ph="ana@tunegocio.com", bot="Deja esto vacío",
  done_h2='Tus números van en <span class="nw">camino<i class="dt"></i></span>',
  done_p='Revisa tu correo <b id="d-mail"></b> en los próximos minutos. Si los números te cuadran, respóndenos y agendamos una llamada.',
  ben=[("Gana visibilidad desde el primer día", "Apareces en todas las guías de tu sector, en inglés y en español."),
       ("Te mandamos clientes y les damos seguimiento hasta que reservan", "Los viajeros te escriben por WhatsApp o reservan en tu web."),
       ("Te conseguimos reseñas en Google después de cada reserva", "Les escribimos a tus clientes después de su visita y les pedimos que te dejen una reseña."),
       ("Tu tráfico se multiplica cada mes", "Las guías donde apareces crecen sin parar, y creamos nuevas pensadas para tu negocio."),
       ("Mira tus números en minutos", "Antes de decidir nada, mira lo que nuestras guías podrían traerte.")],
  more="Pídelos aquí",
  foot="© 2026 Panamá Spot · Guías de viaje independientes de Panamá",
  foot_links=[("/es/sobre-nosotros", "Sobre nosotros"), ("/es/privacidad", "Privacidad"), ("/es/contacto", "Contacto")],
  js=dict(other="Cuéntanos qué tipo de negocio tienes.", areas="Elige a dónde van tus clientes.", name="Escribe tu nombre.",
          biz="Escribe el nombre de tu negocio.", email="Ese correo no parece correcto.", sending="Enviando…",
          fail="No se pudo enviar. Inténtalo de nuevo en un momento."),
 ),
}
L["en"]["ben3"] = [(t, d.format(who="business", place="")) for _, t, d in BEN3]

def postmark(text, cls="ps-pm"):
    """The original round-2 postmark: thick outer ring, inner ring, text on the ring, solid centre dot, 4 waves."""
    pid = "pm" + re.sub(r"[^a-z]", "", text.lower())[:10]
    return (f'<span class="{cls}" aria-hidden="true"><svg viewBox="0 0 330 200"><defs><path id="{pid}" d="M100,100 m-70,0 a70,70 0 1,1 140,0 a70,70 0 1,1 -140,0"/></defs>'
            '<circle cx="100" cy="100" r="92" fill="none" stroke="currentColor" stroke-width="5"/><circle cx="100" cy="100" r="50" fill="none" stroke="currentColor" stroke-width="3"/>'
            f'<text fill="currentColor" style="font:800 19px var(--sans)"><textPath href="#{pid}" textLength="430" lengthAdjust="spacing">{text}</textPath></text>'
            '<circle cx="100" cy="100" r="22" fill="currentColor"/>'
            '<path d="M206 58 q 14 -12 28 0 t 28 0 t 28 0 t 28 0 M206 86 q 14 -12 28 0 t 28 0 t 28 0 t 28 0 M206 114 q 14 -12 28 0 t 28 0 t 28 0 t 28 0 M206 142 q 14 -12 28 0 t 28 0 t 28 0 t 28 0" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round"/></svg></span>')

def topo(stroke):
    s = stroke.replace("#", "%23")
    return ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='420' height='300' viewBox='0 0 420 300'%3E%3Cg fill='none' stroke='" + s + "' stroke-width='1.3'%3E"
            "%3Cpath d='M318 150c0-38 34-62 70-58s58 40 46 76-52 52-82 40-34-26-34-58z'/%3E"
            "%3Cpath d='M296 152c-2-56 46-90 98-84s84 56 66 108-76 76-118 58-44-30-46-82z'/%3E"
            "%3Cpath d='M272 156c-6-74 58-120 124-112s112 74 88 140-100 102-154 78-52-40-58-106z'/%3E"
            "%3Cpath d='M248 160c-8-94 70-150 150-140s138 92 108 172-124 128-188 98-62-48-70-130z'/%3E"
            "%3Cpath d='M224 166c-10-112 84-180 178-168s164 110 128 206-148 152-222 116-74-58-84-154z'/%3E"
            "%3C/g%3E%3C/svg%3E")

LOGO_MINI = '<span class="ps-logo">Panam<b>á</b><i></i></span>'

# ---------- callout CSS ----------
CSS = """/* Panamá Spot Partners callouts, v5. Built by scripts/partner_preview.py; do not edit by hand. */
.psx{--ps-navy:#05183f;--ps-red:#da121a;--ps-red-d:#b70e15;--ps-paper:var(--beige,#fafaf9);--ps-ink:#161b26;--ps-soft:#2c3240;--ps-muted:#6b7180;--ps-ring:rgba(22,27,38,.09);font-family:var(--sans);color:var(--ps-ink)}
.psx a{text-decoration:none}
.psx p{margin:0}
.ps-row{display:flex;align-items:center;gap:10px 16px;flex-wrap:wrap}
.ps-lbl{display:inline-flex;align-items:center;gap:8px;font:600 13.5px/1.2 var(--sans);color:var(--ps-ink)}
.ps-lbl::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--ps-red);flex:none}
.ps-tag{font:600 11.5px/1 var(--sans);color:var(--ps-muted);padding:5px 9px;border-radius:999px;box-shadow:inset 0 0 0 1px var(--ps-ring)}
.ps-t{font:550 clamp(28px,2.6vw,36px)/1.04 var(--serif);color:var(--ps-navy);text-wrap:balance}
.ps-t i{font-style:normal;color:var(--ps-red)}
.ps-p{font-size:16px;line-height:1.55;color:var(--ps-soft)}
.ps-p strong{font-weight:700;color:var(--ps-navy)}
.ps-btn{display:inline-flex;align-items:center;gap:12px;background:var(--ps-red);color:#fff !important;font:700 15.5px/1 var(--sans);padding:8px 8px 8px 22px;border-radius:999px;transition:background .15s;white-space:nowrap;box-shadow:0 10px 24px -12px rgba(218,18,26,.75)}
.ps-btn i{width:34px;height:34px;border-radius:50%;background:rgba(255,255,255,.2);display:grid;place-items:center;transition:transform .2s}
.ps-btn i svg{width:17px;height:17px}
.ps-btn:hover{background:var(--ps-red-d)}
.ps-btn:hover i{transform:translateX(3px)}
/* "Spot open": the site's glass, plain red dot */
.ps-open{position:absolute;display:inline-flex;align-items:center;gap:7px;font:700 12.5px/1 var(--sans);padding:8px 12px;border-radius:999px;color:var(--ps-navy);background:#fff;box-shadow:0 2px 8px rgba(3,14,38,.18);white-space:nowrap}
.ps-open::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--ps-red)}
.ps-pm{display:block;color:var(--ps-red);pointer-events:none}
.ps-pm svg{display:block;width:100%;height:auto}
.ps-sw{display:block;filter:drop-shadow(0 1px 1.5px rgba(30,25,20,.16)) drop-shadow(0 2px 3px rgba(30,25,20,.07))}
.ps-stamp{--h:5px;position:relative;display:block;padding:7px;background:#fff;
  -webkit-mask:radial-gradient(circle 3.4px at 50% 50%,#0000 98%,#000) calc(-1*var(--h)) calc(-1*var(--h))/calc(2*var(--h)) calc(2*var(--h)) round,linear-gradient(#000 0 0) content-box;
  mask:radial-gradient(circle 3.4px at 50% 50%,#0000 98%,#000) calc(-1*var(--h)) calc(-1*var(--h))/calc(2*var(--h)) calc(2*var(--h)) round,linear-gradient(#000 0 0) content-box}
.ps-stamp .ps-in{position:relative;display:block;aspect-ratio:4/5;overflow:hidden;background:#e9e6e0}
.ps-stamp img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.ps-logo{font:550 17px/1 var(--serif);justify-self:start;color:var(--ps-navy);white-space:nowrap}
.ps-logo b{font-weight:inherit;color:var(--ps-red)}
.ps-logo i{display:inline-block;width:.19em;height:.19em;border-radius:50%;background:var(--ps-red);margin-left:.04em}

/* 1 banner: "Your hotel here." */
.ps-banner{position:relative;display:grid;grid-template-columns:150px minmax(0,1fr) auto;gap:30px;align-items:center;margin-top:30px;padding:26px 30px 26px 28px;border-radius:24px;overflow:hidden;
  background:var(--ps-paper) url("TOPO_BEIGE") right -60px center/520px auto no-repeat}
.ps-banner .ps-vis{position:relative;padding:4px 0 8px}
.ps-banner .ps-sw{transform:rotate(-3deg);transition:transform .3s}
.ps-banner:hover .ps-sw{transform:rotate(-1deg) translateY(-2px)}
.ps-banner .ps-open{left:50%;bottom:16px;transform:translateX(-50%)}
.ps-banner .ps-vis .ps-pm{position:absolute;width:132px;left:-26px;top:-18px;opacity:.92;transform:rotate(-12deg)}
.ps-banner .ps-bd{display:grid;gap:8px;align-content:center}
.ps-banner .ps-tag{justify-self:start;margin-bottom:2px}
.ps-banner .ps-t{font-size:clamp(36px,3.6vw,48px);line-height:.98}
.ps-banner .ps-p{font-size:15.5px;max-width:36ch}
.ps-banner .ps-go{align-self:center}
@media (max-width:760px){.ps-banner{grid-template-columns:120px minmax(0,1fr);gap:18px 22px;padding:22px 22px 24px}.ps-banner .ps-go{grid-column:1/-1;justify-self:start}}
@media (max-width:480px){.ps-banner{grid-template-columns:1fr}.ps-banner .ps-vis{width:130px}.ps-banner .ps-vis .ps-pm{width:110px;left:-18px}}

/* 2 offer: beige with a red stage; the listing card and message stickers popping on */
.ps-offer{position:relative;overflow:hidden;margin-top:30px;border-radius:26px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.86fr);background:var(--ps-paper)}
.ps-offer .ps-l{padding:clamp(24px,3.4vw,38px);display:grid;gap:22px;align-content:center}
.ps-offer .ps-t{font-size:clamp(32px,3.3vw,44px);line-height:1}
.ps-ben{list-style:none;padding:0;margin:0;display:grid;gap:20px}
.ps-ben li{display:grid;grid-template-columns:36px minmax(0,1fr);gap:14px;align-items:start}
.ps-ben .ps-ic{position:relative;width:36px;height:36px;color:var(--ps-navy)}
.ps-ben .ps-ic svg{width:36px;height:36px}
.ps-ben .ps-ic::after{content:"";position:absolute;right:-3px;top:-2px;width:8px;height:8px;border-radius:50%;background:var(--ps-red)}
.ps-ben b{display:block;font:650 17.5px/1.25 var(--sans);color:var(--ps-navy);margin:2px 0 3px}
.ps-ben span{display:block;font-size:14.5px;line-height:1.5;color:var(--ps-soft)}
.ps-offer .ps-btn{justify-self:start}
.ps-stage{position:relative;display:block;min-height:566px;overflow:hidden;
  background:url("TOPO_RED") center/520px auto no-repeat,radial-gradient(120% 80% at 80% 0%,#ea2630 0%,rgba(234,38,48,0) 60%),linear-gradient(165deg,#da121a 0%,#bd0f17 60%,#a20c13 100%)}
.ps-lst{position:absolute;left:50%;top:44px;width:min(246px,72%);transform:translateX(-50%) rotate(-2deg);background:#fff;border-radius:18px;padding:8px;color:var(--ps-ink);box-shadow:0 26px 50px -20px rgba(60,0,0,.6)}
.ps-lst .ps-ph{position:relative;display:block;aspect-ratio:16/10;border-radius:12px;overflow:hidden}
.ps-lst .ps-ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.ps-lst .ps-pill{position:absolute;left:8px;top:8px;font:700 11.5px/1 var(--sans);padding:6px 9px;border-radius:999px;background:#fff;color:var(--ps-navy)}
.ps-lst .ps-tx{display:grid;gap:6px;padding:12px 8px 6px}
.ps-lst .ps-nm{font:550 24px/1.02 var(--serif);color:var(--ps-navy)}
.ps-lst .ps-ln{font-size:13px;line-height:1.45;color:var(--ps-soft)}
.ps-lst .ps-wa{display:flex;align-items:center;justify-content:center;gap:8px;margin-top:4px;background:var(--ps-red);color:#fff;font:700 13px/1 var(--sans);padding:11px 14px;border-radius:999px}
.ps-lst .ps-wa svg{width:15px;height:15px}
.ps-badge{position:absolute;right:-15px;top:-15px;z-index:3;min-width:38px;height:38px;padding:0 10px;border-radius:999px;background:var(--ps-red);color:#fff;font:800 17px/32px var(--sans);text-align:center;border:3px solid #fff;box-shadow:0 8px 18px rgba(60,0,0,.45);visibility:hidden}
.ps-badge.pop{animation:psPop .5s cubic-bezier(.3,1.7,.5,1)}
@keyframes psPop{0%{transform:scale(.4)}100%{transform:scale(1)}}
.ps-stk{position:absolute;z-index:2;width:min(232px,66%);display:grid;grid-template-columns:34px minmax(0,1fr);gap:8px;align-items:start;padding:9px 11px 10px 9px;background:#fff;border-radius:16px;box-shadow:0 0 0 3px #fff,0 14px 30px -10px rgba(50,0,0,.55);opacity:0;transform:scale(1.35) rotate(var(--r));pointer-events:none}
.ps-stk.on{opacity:1;transform:scale(1) rotate(var(--r));transition:transform .45s cubic-bezier(.25,1.6,.45,1),opacity .15s}
.ps-stk.off{opacity:0;transform:scale(.9) rotate(var(--r));transition:opacity .35s,transform .35s}
.ps-stk img{width:34px;height:34px;border-radius:50%;object-fit:cover}
.ps-stk small{display:flex;align-items:center;gap:5px;font:700 10.5px/1 var(--sans);color:#128C4B;margin:2px 0 4px}
.ps-stk small svg{color:#25D366}
.ps-stk small svg{width:11px;height:11px}
.ps-stk p{font-size:13px;line-height:1.35;color:var(--ps-ink)}
.ps-stk.s1{--r:-6deg;left:3%;top:286px}
.ps-stk.s2{--r:5deg;right:2%;top:262px}
.ps-stk.s3{--r:-2deg;left:8%;top:372px}
.ps-stk.s4{--r:4deg;right:4%;top:414px}
.ps-stk.s5{--r:-4deg;left:16%;top:470px}
@media (prefers-reduced-motion:reduce){.ps-stk.on,.ps-stk.off{transition:none}.ps-badge.pop{animation:none}}
@media (max-width:760px){.ps-offer{grid-template-columns:1fr}.ps-stage{min-height:566px}}

/* 3 rail: same footprint as the E-Valley rail card; title only */
.rail-in:has(.ps-rail){gap:24px}
.ps-rail{display:grid;gap:4px;padding:8px;border-radius:18px;background:var(--ps-paper)}
.ps-rail .ps-ph{position:relative;display:block;aspect-ratio:5/2;border-radius:12px;overflow:hidden}
.ps-rail .ps-ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.ps-rail .ps-open{top:8px;right:8px;font-size:12px;padding:7px 10px}
.ps-rail .ps-bd{display:grid;gap:12px;padding:10px 10px 8px}
.ps-rail .ps-sub{margin:-9px 0 2px;font:500 14px/1.35 var(--sans);color:var(--ps-muted)}
.ps-rail .ps-t{font:700 24px/1.15 var(--sans);letter-spacing:-.01em;color:var(--ps-navy)}
.ps-rail .ps-btn{justify-content:space-between;font-size:14px;padding:6px 6px 6px 16px}
.ps-rail .ps-btn i{width:28px;height:28px}

/* 4 closer: the free numbers */
.ps-closer{position:relative;display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);background:var(--ps-navy);border-radius:28px;overflow:hidden;color:#fff}
.ps-closer .ps-bd{padding:clamp(28px,4vw,58px);display:grid;gap:20px;align-content:center}
.ps-closer .ps-lbl{color:#fff}
.ps-closer .ps-tag{color:rgba(255,255,255,.78);box-shadow:inset 0 0 0 1px rgba(255,255,255,.26)}
.ps-closer .ps-t{color:#fff;font-size:clamp(40px,4vw,58px);line-height:1}
.ps-closer .ps-t i{color:#ff3b43}
.ps-get{display:grid;gap:10px}
.ps-get > span{font:600 14px/1.2 var(--sans);color:rgba(255,255,255,.7)}
.ps-get ul{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.ps-get li{display:grid;grid-template-columns:26px minmax(0,1fr);gap:12px;align-items:center;font:400 17px/1.35 var(--sans);color:rgba(255,255,255,.92)}
.ps-get li.dn{font-weight:600;color:#fff}
.ps-get li.dn::before{background-color:#e4e5e8 !important}
.ps-get li.dn::before{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2305183f' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 5v14M6 13l6 6 6-6'/%3E%3C/svg%3E")}
.ps-get li::before{content:"";width:26px;height:26px;border-radius:50%;background:var(--ps-red) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='white' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M20 6 9 17l-5-5'/%3E%3C/svg%3E") center/14px no-repeat}
.ps-cta{display:grid;gap:12px;justify-items:start;margin-top:6px}
.ps-closer .ps-btn{font-size:16.5px;padding:10px 10px 10px 26px}
.ps-closer .ps-btn i{width:38px;height:38px}
.ps-tr{display:flex;flex-wrap:wrap;gap:8px 20px;list-style:none;margin:0;padding:0}
.ps-tr li{display:inline-flex;align-items:center;gap:7px;font:600 13.5px/1.2 var(--sans);color:rgba(255,255,255,.62)}
.ps-tr svg{width:17px;height:17px;color:rgba(255,255,255,.5)}
.ps-closer .ps-vis{position:relative;min-height:540px}
.ps-closer .ps-vis > img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.ps-mail{position:absolute;z-index:1;left:clamp(20px,7%,60px);top:50%;transform:translateY(-50%) rotate(-1.2deg);width:min(350px,84%);background:#fff;border-radius:20px;color:var(--ps-ink);box-shadow:0 30px 60px -24px rgba(0,0,0,.6)}
.ps-mail .ps-pm{position:absolute;width:116px;right:-30px;top:-34px;transform:rotate(-10deg);opacity:.92}
.ps-mh{display:grid;gap:5px;padding:16px 18px 13px;border-bottom:1px solid var(--ps-ring)}
.ps-mh .ps-logo{font-size:21px}
.ps-mh span{font-size:12px;color:var(--ps-muted)}
.ps-mb{padding:14px 18px 16px;display:grid;gap:2px}
.ps-mb h4{margin:0 0 6px;font:550 23px/1.08 var(--serif);color:var(--ps-navy)}
.ps-mr{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:9px 0;border-top:1px solid var(--ps-ring);font-size:13.5px;color:var(--ps-soft)}
.ps-mr b{font:700 18px/1 var(--sans);color:var(--ps-navy);filter:blur(5px);user-select:none;white-space:nowrap;flex:none}
.ps-mr.hl b{color:var(--ps-red)}
.ps-mb .ps-mf{margin-top:8px;display:flex;align-items:center;gap:8px;padding:10px 12px;border-radius:12px;background:var(--ps-paper);font:600 12.5px/1.35 var(--sans);color:var(--ps-navy)}
.ps-mb .ps-mf::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--ps-red);flex:none}
@media (max-width:900px){.ps-closer{grid-template-columns:minmax(0,1fr)}.ps-closer .ps-vis{min-height:500px;order:-1}.ps-mail{left:50%;transform:translate(-50%,-50%) rotate(-1.2deg)}}
@media (max-width:640px){.ps-closer .ps-vis{min-height:480px}.ps-mail .ps-pm{right:-6px;top:-30px;width:96px}.ps-get li{font-size:16px}}
/* Phones: the long CTA (Spanish above all) wraps inside the card instead of widening it */
@media (max-width:640px){.ps-closer .ps-bd{padding:30px 22px 28px}.ps-closer .ps-t{font-size:clamp(34px,10vw,42px)}.ps-mail{width:min(340px,calc(100% - 36px))}
 .ps-closer .ps-btn{white-space:normal;max-width:100%;font-size:15.5px;line-height:1.25;padding:8px 8px 8px 20px}.ps-closer .ps-btn i{flex:none}
 .ps-btn{max-width:100%}.ps-btn i{flex:none}}
""".replace("TOPO_BEIGE", topo("#ecebe7")).replace("TOPO_RED", topo("#ef4a51"))

STICK_JS = """<script>(function(){if(window.__psStk)return;window.__psStk=1;
function run(st){var s=[].slice.call(st.querySelectorAll('.ps-stk')),b=st.querySelector('.ps-badge'),i=0,go=0;
 function badge(n){b.textContent=n;b.style.visibility=n?'visible':'hidden';b.classList.remove('pop');void b.offsetWidth;if(n)b.classList.add('pop')}
 if(matchMedia('(prefers-reduced-motion: reduce)').matches){s.slice(0,3).forEach(function(x){x.classList.add('on')});badge(3);return}
 function step(){if(i<s.length){s[i].classList.remove('off');s[i].classList.add('on');i++;badge(i);setTimeout(step,1300)}
  else setTimeout(function(){s.forEach(function(x){x.classList.add('off');x.classList.remove('on')});setTimeout(function(){i=0;badge(0);setTimeout(step,500)},450)},2800)}
 new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting&&!go){go=1;setTimeout(step,400)}})},{threshold:.4}).observe(st)}
document.querySelectorAll('.ps-stage').forEach(run)})();</script>"""

# ---------- the four blocks: one generic set that fits any guide page ----------
def blocks(n, lang="en"):
    img = lambda p: f'/images/v2/{p}'
    t, PU = L[lang], PARTNERS_URL[lang]
    banner = f"""<!--psx:banner-->
<aside class="psx ps-banner" aria-label="{t['aria']}">
  <a class="ps-vis" href="{PU}" tabindex="-1" aria-hidden="true">
    <span class="ps-sw"><span class="ps-stamp"><span class="ps-in"><img src="{img(n['img_banner'])}" alt="" loading="lazy" decoding="async"/></span></span></span>
    <span class="ps-open">{t['spot_open']}</span>
    {postmark(n['pm'])}
  </a>
  <div class="ps-bd">
    <p class="ps-t">{t['here']}<i>.</i></p>
    <p class="ps-p">{t['banner_p1']}</p>
    <p class="ps-p"><strong>{t['banner_p2']}</strong></p>
  </div>
  <a class="ps-btn ps-go" href="{PU}">{t['find_how']} {ARROW}</a>
</aside><!--/psx-->
"""
    ben = "".join(f'<li><span class="ps-ic">{ic(p)}</span><div><b>{bt}</b><span>{bd}</span></div></li>' for (p, _, _), (bt, bd) in zip(BEN3, t["ben3"]))
    stk = "".join(f'<span class="ps-stk s{k + 1}"><img alt="" src="{FACES[k]}" loading="lazy"/><span><small>{WA}WhatsApp</small><p>{m}</p></span></span>' for k, m in enumerate(n["msgs"]))
    offer = f"""<!--psx:offer-->
<aside class="psx ps-offer" aria-label="{t['aria']}">
  <div class="ps-l">
    <div class="ps-row"><span class="ps-lbl">{t['label']}</span></div>
    <p class="ps-t">{t['offer_t']}<i>.</i></p>
    <ul class="ps-ben">{ben}</ul>
    <a class="ps-btn" href="{PU}">{t['find_how']} {ARROW}</a>
  </div>
  <a class="ps-stage" href="{PU}" tabindex="-1" aria-hidden="true">
    <span class="ps-lst"><span class="ps-badge">0</span><span class="ps-ph"><img src="{img(n['img_offer'])}" alt="" loading="lazy" decoding="async"/><span class="ps-pill">{t['local_partner']}</span></span>
      <span class="ps-tx"><span class="ps-nm">{t['your_biz']}</span><span class="ps-ln">{n['offer_ln']}</span><span class="ps-wa">{WA} {t['wa_btn']}</span></span></span>
    {stk}
  </a>
</aside>
{STICK_JS}<!--/psx-->
"""
    rail = f"""<!--psx:rail-->
<aside class="psx ps-rail" aria-label="{t['aria']}">
  <a class="ps-ph" href="{PU}" tabindex="-1" aria-hidden="true"><img src="{img(n['img_rail'])}" alt="" loading="lazy" decoding="async"/><span class="ps-open">{t['spot_open']}</span></a>
  <div class="ps-bd">
    <p class="ps-t">{t['here']}<i>.</i></p>
    <p class="ps-sub">{t['rail_sub']}</p>
    <a class="ps-btn" href="{PU}">{t['find_how']} {ARROW}</a>
  </div>
</aside><!--/psx-->
"""
    trust = "".join(f"<li>{ic(p)}{tt}</li>" for (p, _), tt in zip(TRUST3, t["trust"]))
    gi = t["get_items"]
    mr = t["mail_rows"]
    closer = f"""<!--psx:closer-->
<section class="wrap band"><aside class="psx ps-closer" aria-label="{t['aria']}">
  <div class="ps-bd">
    <div class="ps-row"><span class="ps-lbl">{t['label']}</span></div>
    <p class="ps-t">{t['closer_t']}</p>
    <div class="ps-get"><span>{t['get_head']}</span><ul>
      <li>{gi[0]}</li>
      <li>{gi[1]}</li>
      <li>{gi[2]}</li>
      <li class="dn">{gi[3]}</li></ul></div>
    <div class="ps-cta"><a class="ps-btn" href="{PU}">{t['cta']} {ARROW}</a><ul class="ps-tr">{trust}</ul></div>
  </div>
  <a class="ps-vis" href="{PU}" tabindex="-1" aria-hidden="true"><img src="{img(n['img_closer'])}" alt="" loading="lazy" decoding="async"/>
    <div class="ps-mail">{postmark(n['pm'])}
      <div class="ps-mh">{LOGO_MINI}<span>{t['mail_to']}</span></div>
      <div class="ps-mb"><h4>{t['mail_h']}</h4>
        <div class="ps-mr"><span>{mr[0]}</span><b>2,340</b></div>
        <div class="ps-mr"><span>{mr[1]}</span><b>31</b></div>
        <div class="ps-mr"><span>{mr[2]}</span><b>9</b></div>
        <div class="ps-mr hl"><span>{mr[3]}</span><b>$2,700</b></div>
        <span class="ps-mf">{t['mail_f']}</span></div>
    </div></a>
</aside></section><!--/psx-->
"""
    return banner, offer, rail, closer

# Non-specific on purpose (owner, 2026-12-03): no sector, no place, the same copy and photos on every page,
# so the blocks can drop into the four E-Valley slots (<!--evx:banner|offer|rail|closer-->) of any guide as they are.
GENERIC = dict(who="business", place="", pm="PANAMÁ SPOT · PARTNERS ·",
    img_banner="arched-windows-and-wrought-iron-balconies-11962310-gallery.webp",   # A1 (picked 2026-12-03)
    img_offer="a-long-green-roofed-lodge-sits-2831015b-gallery.webp",   # Finca Lérida lodge (A4), picked 2026-12-03
    img_rail="sailboats-anchored-in-the-bay-with-5005136-wide.webp",   # E3
    img_closer="isla-perro-en-la-comarca-guna-yala-hero-1920.webp",   # option 10, Isla Perro (the owner's pick, 2026-12-03). CC BY-SA 3.0, Mónica J. Mora: credit it
    offer_ln="Your photos and best rate, on every guide.",
    msgs=["Hi! Are you free this Saturday? We're two.", "How much is it for two people?",
          "¡Hola! ¿Tienen disponibilidad el domingo?", "Can we book for next Friday?",
          "Found you on Panamá Spot. Any space this week?"])

GENERIC_ES = dict(GENERIC, pm=L["es"]["pm"], offer_ln="Tus fotos y tu mejor precio, en cada guía.",
    msgs=["¡Hola! ¿Tienen espacio este sábado? Somos dos.", "¿Cuánto sale para dos personas?",
          "Hi! Do you have availability on Sunday?", "¿Podemos reservar para el viernes que viene?",
          "Los encontré en Panamá Spot. ¿Hay cupo esta semana?"])


# ---------- photo options for the generic callouts (preview only: pick one set, then copy it into GENERIC) ----------
# Every photo is from a guide that places it in Panama. Order per set: banner stamp, mid-article listing, right column, closer.
# Only the closer is still open (2026-12-03): the user wants a beach photo there. Option 1 is the current one.
CLOSER_OPTS = [("red-frog-beach-island-resort", "Red Frog Beach from the air", "Bocas del Toro"),
               ("red-frog-beach-bastimentos-3", "Bastimentos coastline from the air", "Bocas del Toro"),
               ("aerial-view-of-a-curved-beach-cfcd981f", "Santa Catalina from the air", "Veraguas"),
               ("isla-en-guna-yala", "White sand and palms", "Guna Yala"),
               ("playa-blanca-saboga", "Playa Blanca, Isla Saboga", "Pearl Islands"),
               ("isla-iguana", "Swimmers at Isla Iguana", "Azuero"),
               ("morrodub-cayos-holandeses-san-blas-panam-c3", "Leaning palms, Cayos Holandeses", "Guna Yala"),
               ("palm-lined-beach-on-isla-bolanos-d45b842a", "Palm-lined beach, Isla Bolaños", "Gulf of Chiriquí"),
               ("pa-contadora-archipelag-wysp-per-c5-82owych", "Sandy beach on Contadora", "Pearl Islands"),
               ("isla-perro-en-la-comarca-guna-yala", "Isla Perro from the water", "Guna Yala"),
               ("isla-pelicano-san-blas-panama-sg105536", "Isla Pelícano", "Guna Yala"),
               ("a-small-island-of-wind-bent-b2e37ce3", "Wind-bent palms on a tiny island", "Guna Yala"),
               ("a-guna-canoe-in-clear-shallow-6e57eb7a", "Guna canoe in the shallows", "Guna Yala")]
# hero-1920 copies made 2026-12-03 from Wikimedia Commons originals (credit them if used):
#   Isla Perro: "Isla Perro en la Comarca Guna Yala.JPG", Mónica J. Mora, CC BY-SA 3.0
#   Isla Pelícano: "Isla Pelicano - San Blas - Panama (SG105536).jpg", Felipe Valduga, CC BY 2.0
CLOSER_DEFAULT = "10"   # Isla Perro (owner's pick, 2026-12-03)
_V2 = set(p.name for p in (P / "images/v2").glob("*.webp"))
def photo(base, big=False):
    """Best existing size of a library photo: the tallest copy for the closer, a small one for the rest."""
    import subprocess
    sufs = [suf for suf in ("-hero-1920", "-hero-1280", "-gallery", "-wide", "-hero-960") if base + suf + ".webp" in _V2]
    if not sufs:
        raise FileNotFoundError(base)
    if big:
        h = lambda suf: int(subprocess.run(["magick", "identify", "-format", "%h", str(P / "images/v2" / (base + suf + ".webp"))], capture_output=True, text=True).stdout or 0)
        return f"/images/v2/{base}{max(sufs, key=h)}.webp"
    for suf in ("-gallery", "-hero-960", "-wide", "-hero-1280", "-hero-1920"):
        if suf in sufs:
            return f"/images/v2/{base}{suf}.webp"

SWITCH = """<style>
.pp-sw{position:absolute;z-index:20;top:8px;right:8px;display:flex;gap:2px;padding:3px;border-radius:999px;background:rgba(255,255,255,.92);box-shadow:0 2px 8px rgba(3,14,38,.18);font:700 10.5px/1 var(--sans)}
.pp-sw button{all:unset;cursor:pointer;width:20px;height:20px;border-radius:50%;display:grid;place-items:center;color:#05183f}
.pp-sw button:hover{background:rgba(5,24,63,.08)}
.pp-sw button[aria-pressed="true"]{background:#da121a;color:#fff}
.ps-rail{position:relative}
.ps-offer > .pp-sw{top:auto;bottom:8px}
</style>
<script>(function(){var O=__OPTS__,T=[[".ps-banner",".ps-stamp img"],[".ps-offer",".ps-lst .ps-ph img"],[".ps-rail",".ps-ph img"],[".ps-closer",".ps-vis > img"]];
T.forEach(function(t,slot){var box=document.querySelector(t[0]);if(!box||!O[Object.keys(O)[0]][slot][0])return;var img=box.querySelector(t[1]),sw=document.createElement("div");sw.className="pp-sw";sw.setAttribute("aria-label","Photo option");
 Object.keys(O).forEach(function(k,i){var b=document.createElement("button");b.type="button";b.textContent=k;b.title=O[k][slot][1];b.setAttribute("aria-pressed",k==="__DEF__");
  b.addEventListener("click",function(e){e.preventDefault();e.stopPropagation();img.src=O[k][slot][0];sw.querySelectorAll("button").forEach(function(x){x.setAttribute("aria-pressed",x===b)})});sw.appendChild(b)});
 img.src=O["__DEF__"][slot][0];box.appendChild(sw)})})();</script>"""

def switch_html():
    import json
    opts = {str(n + 1): [[None, ""], [None, ""], [None, ""], [photo(b, big=True), t]] for n, (b, t, _) in enumerate(CLOSER_OPTS)}
    return SWITCH.replace("__OPTS__", json.dumps(opts, ensure_ascii=False)).replace("__DEF__", CLOSER_DEFAULT)

def photo_options_page():
    h = (P / "contact.html").read_text(); head = h.split("</head>", 1)[0] + "</head>\n"
    css = """<style>body{background:#fff;margin:0}.po{width:min(1320px,100% - 48px);margin:0 auto;padding:48px 0 80px;font-family:var(--sans);color:var(--ink)}
.po h1{margin:0;font:650 clamp(34px,3.6vw,52px)/1.02 var(--serif);color:var(--navy)}.po h1 i{font-style:normal;color:var(--red)}
.po .lead{margin:14px 0 0;max-width:46rem;font-size:17px;line-height:1.6;color:var(--body)}.po .lead a{color:var(--red);font-weight:700}
.g{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px 22px;margin-top:40px}
.cell figure{margin:0;aspect-ratio:6/5;border-radius:14px;overflow:hidden;background:#eee}.cell img{display:block;width:100%;height:100%;object-fit:cover}
.cell .t{margin-top:9px;font:650 15px/1.3 var(--sans);color:var(--navy)}.cell .t em{font-style:normal;color:var(--red);margin-right:6px}.cell .m{font:500 13px/1.35 var(--sans);color:var(--muted);margin-top:2px}
@media (max-width:800px){.g{grid-template-columns:1fr 1fr}}</style>"""
    cells = "".join(f'<div class="cell"><figure><img src="{photo(b, big=True)}" alt="" loading="lazy"/></figure><div class="t"><em>{n + 1}</em>{t}{" (favourite so far)" if str(n + 1) == CLOSER_DEFAULT else ""}</div><div class="m">{m}</div></div>'
                    for n, (b, t, m) in enumerate(CLOSER_OPTS))
    body = (f'<body><main class="po"><h1>A beach photo for the closer<i>.</i></h1><p class="lead">Banner, mid-article and right column are set. The closer (behind the “Your numbers” email) is the last one open. '
            f'Try them in place on <a href="/preview/partner-callouts-casco.html">the Casco Viejo guide</a> with the 1–13 switch on the closer. It opens on 5, your favourite so far.</p><div class="g">{cells}</div></main></body></html>')
    (OUT / "partner-photo-options.html").write_text(noindex(head.replace("</head>\n", css + "</head>\n"), "Preview: beach photos for the partner closer") + body)

HEAD_EXTRA = '<meta name="robots" content="noindex, nofollow"><link rel="stylesheet" href="/css/partner-cta.css">'

def noindex(h, title):
    h = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', h, count=1, flags=re.S)
    h = re.sub(r'<meta[^>]*name="robots"[^>]*>', '', h)
    h = re.sub(r'<link[^>]*rel="canonical"[^>]*>', '', h)
    h = re.sub(r'<link[^>]*hreflang=[^>]*>', '', h)
    return h.replace('</head>', HEAD_EXTRA + '\n</head>', 1)

def casco_page():
    h = (P / "articles/best-boutique-hotels-casco-viejo.html").read_text()
    b, o, r, c = blocks(GENERIC)
    h = h.replace('<section class="sec" id="hotels-compared">', b + '<section class="sec" id="hotels-compared">', 1)
    h = h.replace('</section><section class="sec" id="sofitel-legend">', '</section>' + o + '<section class="sec" id="sofitel-legend">', 1)
    h = re.sub(r'(<div class="know">.*?</div>)', lambda m: m.group(1) + r, h, count=1, flags=re.S)
    h = re.sub(r'(<section class="band gband">.*?</section>)', lambda m: m.group(1) + c, h, count=1, flags=re.S)
    assert h.count('<!--psx:') == 4, h.count('<!--psx:')
    h = h.replace("</body>", switch_html() + "\n</body>", 1)
    (OUT / "partner-callouts-casco.html").write_text(noindex(h, "Preview: partner callouts (generic), Casco Viejo hotels guide"))

def caldera_page():
    h = (P / "articles/caldera-hot-springs-boquete.html").read_text()
    b, o, r, c = blocks(GENERIC)
    for key, new in (("banner", b), ("offer", o), ("rail", r), ("closer", c)):
        h, k = re.subn(r'<!--evx:' + key + r'-->.*?<!--/evx-->\n?', lambda m: new, h, count=1, flags=re.S)
        assert k == 1, key
    (OUT / "partner-callouts-caldera.html").write_text(noindex(h, "Preview: partner callouts (generic), Caldera hot springs guide"))

def es_caldera_page():
    h = (P / "es/articles/aguas-termales-caldera-boquete.html").read_text()
    b, o, r, c = blocks(GENERIC_ES, "es")
    for key, new in (("banner", b), ("offer", o), ("rail", r), ("closer", c)):
        h, k = re.subn(r'<!--evx:' + key + r'-->.*?<!--/evx-->\n?', lambda m: new, h, count=1, flags=re.S)
        assert k == 1, key
    (OUT / "es").mkdir(exist_ok=True)
    (OUT / "es/partners-bloques-caldera.html").write_text(noindex(h, "Vista previa: bloques de Panamá Spot Partners, guía de las aguas termales de Caldera"))

# ---------- the partner page ----------
UR_EXT = "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF"
UR_LAT = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
LOCAL_HANKEN = ('<link rel="preload" as="font" type="font/woff2" href="/fonts/HankenGrotesk-latin.woff2" crossorigin><style>'
    + "".join(f"@font-face{{font-family:'Hanken Grotesk';font-style:normal;font-weight:400 700;font-display:swap;src:url(/fonts/HankenGrotesk-{f}.woff2) format('woff2');unicode-range:{u}}}"
              for f, u in (("latin-ext", UR_EXT), ("latin", UR_LAT)))
    + "@font-face{font-family:'Hanken Fallback';src:local('Arial'),local('ArialMT');font-weight:400 600;size-adjust:101%;ascent-override:99%;descent-override:29.7%;line-gap-override:0%}"
    + "@font-face{font-family:'Hanken Fallback';src:local('Arial Bold'),local('Arial-BoldMT');font-weight:650 900;size-adjust:95%;ascent-override:105.3%;descent-override:31.6%;line-gap-override:0%}"
    + ":root{--sans:'Hanken Grotesk','Hanken Fallback','Helvetica Neue',Arial,sans-serif}</style>")
PAGE_BEN = [
    (I_EYE, "Boost your visibility immediately", "Featured on every guide in your sector, in English and Spanish."),
    (I_CHAT, "We send you clients directly and follow up until they book", "Travelers message you on WhatsApp or book on your site."),
    (I_STAR, "We get you Google reviews after each booking", "We message your guests afterwards and ask them to review you."),
    (I_UP, "Traffic multiplies every month", "The guides you're in grow exponentially, and we make new ones based on your business."),
    (I_NUM, "See your numbers in minutes", "Before you decide anything, see what our guides could bring you."),
]

L["en"]["ben"] = [(t, d) for _, t, d in PAGE_BEN]

# Objection-led; the <b> part answers the question on its own.
FAQ = [
    ("Will this actually bring me bookings?",
     "<b>You'll see the numbers before you pay anything.</b> Your email shows how many travelers read the guides in your niche, and how many bookings that could mean for you."),
    ("Is $500 a month worth it for a business my size?",
     "It's $500 a month plus 10% of the bookings we bring. <b>Your numbers show you whether it pays off, before you decide.</b>"),
    ("I already get customers from Booking, Airbnb or Google. Why add this?",
     "<b>These are travelers you aren't reaching yet,</b> found while they're still choosing. They message you directly, and our 10% is less than most booking sites charge."),
    ("What if nobody contacts me?",
     "<b>Then you pay no commission.</b> The 10% only applies to bookings we bring, and your monthly report shows exactly what our guides sent you."),
    ("Do I need to set anything up or change my website?",
     "<b>No. We set everything up for you.</b> Travelers reach you on the WhatsApp, website or booking link you already use."),
    ("Am I committing to anything by sending the form?",
     "<b>No. Your numbers are free, with no commitment.</b> If they make sense for you, we set up a call. If not, that's it."),
]

# The hero stage plays one short animated scene per benefit (PAGE_BEN order).
STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2.6l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.5l-5.9 3.1 1.2-6.5-4.8-4.6 6.6-.9z"/></svg>'
CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
GUIDES = [("arched-windows-and-wrought-iron-balconies-11962310-gallery.webp", "EN", "Things to do in Casco Viejo"),
          ("a-view-over-boquete-in-its-bb7c28cd-hero-960.webp", "ES", "Qué hacer en Boquete"),
          ("a-green-roofed-boat-crosses-turquoise-30826587-wide.webp", "EN", "San Blas islands: the complete guide")]
MSGS0 = ["Hi! Are you free this Saturday? We're two.", "How much is it for two people?",
         "¡Hola! ¿Tienen disponibilidad el domingo?"]
REVIEWS = [(2, "Emma R.", "Best part of our trip. So easy to book on WhatsApp."),
           (3, "Daniel K.", "Super friendly and on time. We'd come back."),
           (8, "Lucía M.", "¡Excelente servicio, 100% recomendado!")]

def stage_html():
    stars = lambda cls="": "".join(f'<span class="{cls}" style="--d:{300 + k * 110}ms">{STAR}</span>' if cls else STAR for k in range(5))
    who = '<em class="pwho">business</em>'
    # 1 visibility: your listing drops into the guides
    s1 = "".join(f'<span class="g g{k} a up" style="--d:{k * 160}ms"><span class="gi"><img src="/images/v2/{im}" alt=""/><b>{lang}</b></span>'
                 f'<span class="gt">{t}</span><span class="gl"></span><span class="gl s"></span>'
                 f'<span class="slot">Spot open<span class="fill a st" style="--d:{1200 + k * 700}ms">{WA}<span>Your {who}</span></span></span></span>'
                 for k, (im, lang, t) in enumerate(GUIDES))
    # 2 clients + follow-up: messages land, we follow up, booked
    s2 = (f'<span class="ps-lst c2 a up" style="--d:0ms"><span class="ps-badge" data-seq="1|2|3" data-at="900|1750|2600"></span>'
          f'<span class="ps-ph"><img id="c2-img" src="/images/v2/brick-street-in-casco-viejo-lined-12085bc2-hero-960.webp" alt=""/><span class="ps-pill">Local partner</span></span>'
          f'<span class="ps-tx"><span class="ps-nm">Your {who}</span><span class="ps-wa">{WA} Message on WhatsApp</span></span></span>'
          + "".join(f'<span class="ps-stk m{k} a" style="--d:{900 + k * 850}ms"><img alt="" src="/preview/img/faces/f{f}.jpg"/><span><small>{WA}WhatsApp</small><p class="c2-m">{m}</p></span></span>'
                    for k, (f, m) in enumerate(zip((1, 6, 4), MSGS0)))
          + f'<span class="fu a up" style="--d:3700ms"><small>{ic(I_LOOP, 2.2)}Panamá Spot · follow-up</small><p>Still keen? They can fit you in this weekend.</p></span>'
          + f'<span class="bk a st" style="--d:5000ms">{CHECK}<b>Booked</b></span>')
    # 3 reviews after each booking
    s3 = (f'<span class="rs a up" style="--d:0ms"><span class="rl">Google reviews</span><span class="rn">Your {who}</span>'
          f'<span class="rst">{stars("a")}</span><span class="rc" data-seq="+1 review|+2 reviews|+3 reviews" data-at="1100|2100|3100" data-z="New reviews"></span></span>'
          + "".join(f'<span class="rv r{k} a up" style="--d:{1100 + k * 1000}ms"><img alt="" src="/preview/img/faces/f{f}.jpg"/><span><b>{n} <i>{STAR * 5}</i></b><p>{q}</p></span></span>'
                    for k, (f, n, q) in enumerate(REVIEWS)))
    # 4 traffic multiplies: new guides every month, your listing on each
    import math
    X0, X1, YB, YT, K, DRAW, D0 = 24, 576, 262, 26, 3.1, 1700, 400
    fy = lambda t: YB - (YB - YT) * (math.exp(K * t) - 1) / (math.exp(K) - 1)
    pts = [(X0 + (X1 - X0) * k / 48, fy(k / 48)) for k in range(49)]
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    area = line + f" L{X1} {YB} L{X0} {YB} Z"
    grid = "".join(f'<path d="M{X0} {y}H{X1}"/>' for y in (YB, 196, 130, 64))
    # month labels on the axis; guide squares land on the line, more each month (1, 2, 3, 5, 7)
    mk = "".join(f'<span class="mx" style="left:{(X0 + (X1 - X0) * m / 5) / 6:.2f}%">Month {m + 1}</span>' for m in range(6))
    fine = [(X0 + (X1 - X0) * k / 600, fy(k / 600)) for k in range(601)]
    arc = [0.0]
    for (ax, ay), (bx, by) in zip(fine, fine[1:]):
        arc.append(arc[-1] + math.hypot(bx - ax, by - ay))
    def at_t(t):
        return fine[min(600, round(t * 600))]
    def t_at_arc(a):
        k = next((n for n, v in enumerate(arc) if v >= a), 600)
        return k / 600
    n_sq = 0
    for seg, cnt in enumerate([1, 2, 3, 5, 7]):
        a0, a1 = arc[seg * 120], arc[(seg + 1) * 120]
        for q in range(cnt):
            x, y = at_t(t_at_arc(a0 + (a1 - a0) * (q + 0.5) / cnt))
            d = D0 + int(DRAW * (x - X0) / (X1 - X0))
            r = (-7, 5, -3, 8, -5, 4)[n_sq % 6]; n_sq += 1
            mk += f'<span class="mk a" style="--d:{d}ms;--r:{r}deg;left:{x / 6:.2f}%;top:{y / 3:.2f}%"><i></i></span>'
    s4 = (f'<span class="ch"><svg viewBox="0 0 600 300" preserveAspectRatio="none" aria-hidden="true"><g class="gr">{grid}</g></svg></span>'
          f'<span class="ln" style="--d:{D0}ms;--t:{DRAW}ms"><svg viewBox="0 0 600 300" preserveAspectRatio="none" aria-hidden="true">'
          f'<defs><linearGradient id="ppg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".34"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
          f'<path d="{area}" fill="url(#ppg)"/><path d="{line}" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg></span>'
          + mk
          + f'<span class="end a" style="--d:{D0 + DRAW}ms;left:{X1 / 6:.2f}%;top:{YT / 3:.2f}%"><i></i></span>'
          + f'<span class="tag a" style="--d:{D0 + DRAW + 200}ms">{ic(I_UP, 2.4)}Your traffic</span>')

    # 5 numbers in minutes: the email arrives
    rows = [("Travelers reading your guides", "1,240"), ("Could message you each month", "176"), ("Bookings you could close", "24"), ("Worth to you each month", "$2,880")]
    s5 = (f'<span class="nt a dn" style="--d:200ms"><span class="nl">P<i></i></span><span><b>Your numbers are ready</b><small>Panamá Spot · to you</small></span><em>now</em></span>'
          f'<span class="ml a up" style="--d:900ms"><span class="mh">{LOGO_MINI}<small>To you · in minutes</small></span><span class="mt">Your numbers<i>.</i></span>'
          + "".join(f'<span class="mr a fd" style="--d:{1700 + k * 420}ms"><span>{a}</span><b>{v}</b></span>' for k, (a, v) in enumerate(rows))
          + '</span>'
          + f'<span class="ck a" style="--d:3800ms">{ic(I_CLOCK, 2.2)}Arrived in minutes</span>'
          + f'<a class="go a" href="#get-numbers" data-to="form" tabindex="-1" aria-label="Get yours" style="--d:5000ms"><svg viewBox="0 0 160 100" aria-hidden="true"><path d="M8 34H92V8.5a4 4 0 0 1 6.6-3L155 47a4 4 0 0 1 0 6L98.6 94.5a4 4 0 0 1-6.6-3V66H8a6 6 0 0 1-6-6V40a6 6 0 0 1 6-6Z" fill="#fff"/></svg></a>'
          + postmark("FREE · NO COMMITMENT ·", "ps-pm pm5 a st").replace('class="ps-pm pm5 a st"', 'class="ps-pm pm5 a st" style="--d:4500ms"'))
    return [s1, s2, s3, s4, s5], [6200, 7600, 6400, 5600, 9000]

TYPES = [("hotel", "Hotel or stay"), ("tours", "Tours & activities"), ("boat", "Boat charter"),
         ("trans", "Transport & flights"), ("re", "Real estate & residency"), ("other", "Other")]
AREAS = [("pty", "Panama City"), ("boq", "Boquete"), ("ev", "El Valle"), ("bocas", "Bocas del Toro"),
         ("sb", "San Blas"), ("pac", "Pacific coast"), ("all", "All of Panama")]

PP_CSS = """<style>
body{background:#fff}
.pp-in{width:min(1320px,100% - 64px);margin:0 auto}
/* the membership card: navy, a red card behind it, gold chip, the postmark as a hologram; tilts toward the mouse */
.pp-card{display:grid;place-items:center;perspective:1500px;margin:clamp(40px,4.4vw,64px) auto 0;padding:10px 40px 20px 0}
.pc-float{width:min(100%,440px);animation:pcFloat 6s ease-in-out infinite}
@keyframes pcFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-12px)}}
.pc-tilt{position:relative;width:100%;aspect-ratio:1.586;transform-style:preserve-3d;transform:rotateX(var(--rx,12deg)) rotateY(var(--ry,-18deg)) rotateZ(-3deg);transition:transform .35s cubic-bezier(.2,.8,.3,1)}
.pc{position:absolute;inset:0;border-radius:24px}
.pc-back{transform:translateZ(-60px) translate(34px,26px) rotateZ(7deg);background:url("TOPO_NAVY") right -60px top -70px/400px auto no-repeat,linear-gradient(140deg,#123574 0%,#05183f 55%,#030e26 100%);
  box-shadow:inset 0 0 0 1px rgba(255,255,255,.14),0 40px 60px -28px rgba(3,14,38,.55)}
.pc-front{overflow:hidden;display:grid;grid-template-rows:auto 1fr auto;padding:clamp(20px,2vw,28px) clamp(22px,2.2vw,30px);color:#fff;
  background:url("TOPO_RED") right -90px bottom -110px/460px auto no-repeat,radial-gradient(110% 90% at 100% 0%,rgba(255,96,102,.55) 0%,rgba(255,96,102,0) 55%),linear-gradient(140deg,#ee2a32 0%,#da121a 45%,#a20c13 100%);
  box-shadow:inset 0 0 0 1px rgba(255,255,255,.2),inset 0 1px 0 rgba(255,255,255,.35),1px 1px 0 #9c0b12,2px 2px 0 #940a11,3px 3px 0 #8a0910,4px 4px 0 #7e080e,0 60px 90px -36px rgba(120,0,0,.6),0 24px 36px -22px rgba(90,0,0,.5)}
.pc-top{display:flex;align-items:baseline;gap:12px}
.pc-logo{font:450 clamp(26px,2.3vw,32px)/1 var(--serif);color:#fff;white-space:nowrap;letter-spacing:.01em}
.pc-tag{font:600 clamp(17px,1.5vw,21px)/1 var(--sans);letter-spacing:.01em;color:rgba(255,255,255,.92)}
.pc-mid{position:relative;display:flex;align-items:center}
.pc-pm{position:absolute;right:-6px;top:46%;width:clamp(150px,14vw,190px);transform:translateY(-50%) rotate(-12deg);color:rgba(255,255,255,.24)}
.pc-bot{display:flex;align-items:flex-end;justify-content:space-between;gap:16px}
.pc-bot small{display:block;font:600 12px/1 var(--sans);color:rgba(255,255,255,.75);margin-bottom:7px}
.pc-bot b{display:block;font:550 clamp(26px,2.4vw,34px)/1 var(--serif);color:#fff;text-shadow:0 1px 0 rgba(90,0,0,.35)}
.pc-bot em{font-style:normal}
.pc-on{display:flex;align-items:center;gap:7px;margin-top:9px;font:600 12.5px/1.2 var(--sans);color:rgba(255,255,255,.9)}
.pc-on::before{content:"";width:7px;height:7px;border-radius:50%;background:#fff;flex:none}
.pc-since{text-align:right}
.pc-since b{font:700 17px/1 var(--sans);text-shadow:none}
.pc-shine{position:absolute;inset:0;border-radius:inherit;pointer-events:none;background:linear-gradient(115deg,rgba(255,255,255,0) 35%,rgba(255,255,255,.2) 47%,rgba(255,255,255,0) 58%);background-size:260% 100%;animation:pcShine 6s ease-in-out infinite}
@keyframes pcShine{0%,100%{background-position:110% 0}50%{background-position:-10% 0}}
@media (prefers-reduced-motion:reduce){.pc-float,.pc-shine{animation:none}}
.pp-hero .pp-in{width:min(1220px,100% - 96px)}
.pp-band{position:relative;height:15vh;min-height:110px;max-height:160px;overflow:hidden;background:#1b2a4a}
.pp-band > img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 57%}
.pp-band::after{content:"";position:absolute;inset:0;background:radial-gradient(60% 140% at 0% 0%,rgba(3,14,38,.55) 0%,rgba(3,14,38,0) 70%),linear-gradient(180deg,rgba(3,14,38,.3) 0%,rgba(3,14,38,0) 60%)}
.pp-band .pp-nav{position:relative;z-index:1;padding:22px 0 0}
.pp-band .logo{font-size:30px;color:#fff;text-shadow:0 1px 3px rgba(3,10,30,.35)}
/* 1 hero: promise on the left, the 2-step opt-in on the right (above the fold) */
.pp-hero{overflow-x:clip;padding-bottom:0}
.pp-top{display:grid;grid-template-columns:minmax(0,1fr);grid-template-areas:"copy" "side" "pts";justify-items:center;padding-top:clamp(44px,4.6vw,72px);padding-bottom:clamp(48px,4.6vw,68px)}
.pp-copy{grid-area:copy;width:min(100%,800px);text-align:left;display:grid;justify-items:start}
.pp-ar .pp-copy{text-align:right;justify-items:end}
.pp-copy h1{margin:0;color:var(--navy);font:700 clamp(38px,4.2vw,60px)/1.08 var(--sans);letter-spacing:0;text-wrap:balance}
@media (min-width:641px){html[lang=es] .pp-copy h1{font-size:clamp(38px,3.7vw,52px)}}   /* Spanish runs longer: keeps the headline on two lines on wide screens */
.pp-copy h1 .dt{display:inline-block;width:.17em;height:.17em;margin-left:.04em;border-radius:50%;background:var(--red)}
.nw{white-space:nowrap}
/* preview-only switches (remove at launch) */
.pv-sw{display:inline-flex;align-items:center;gap:2px;padding:3px 3px 3px 10px;margin-bottom:14px;border-radius:999px;background:#fff;box-shadow:0 0 0 1px var(--line),0 2px 8px rgba(3,14,38,.08);font:700 10.5px/1 var(--sans);color:var(--muted)}
.pv-sw span{margin-right:5px;text-transform:uppercase;letter-spacing:.04em}
.pv-sw button{all:unset;cursor:pointer;width:22px;height:22px;border-radius:50%;display:grid;place-items:center;color:#05183f;font:700 11px/1 var(--sans)}
.pv-sw button:hover{background:rgba(5,24,63,.08)}
.pv-sw button[aria-pressed="true"]{background:#da121a;color:#fff}
.pv-band{position:absolute;z-index:2;right:16px;bottom:12px;margin:0}
.pp-stats{list-style:none;margin:16px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.pp-stats li{display:inline-flex;align-items:center;gap:7px;padding:11px 15px 11px 13px;border-radius:999px;background:var(--beige-2,#f5f5f3);font:500 14px/1 var(--sans);color:var(--body)}
.pp-stats li::before{content:"";flex:none;width:7px;height:7px;border-radius:50%;background:var(--red)}
.pp-stats b{font:800 14.5px/1 var(--sans);color:var(--navy)}
.pp-copy h1 i{font-style:normal;color:var(--red)}
.pp-sub{margin:18px 0 0;max-width:42rem;font-size:clamp(17px,1.47vw,21px);line-height:1.68;letter-spacing:.008em;color:var(--body)}
.pp-sub b{color:var(--navy);font-weight:700}
.pp-pts{grid-area:pts;list-style:none;margin:clamp(34px,3.4vw,46px) 0 0;padding:0;width:min(100%,760px);display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:32px 40px}
.pp-pts li{grid-column:span 2;display:grid;grid-template-columns:26px minmax(0,1fr);gap:14px;align-items:start}
.pp-pts li:nth-child(5){grid-column:2/span 2}
.pp-pts .ic{position:relative;width:26px;height:26px;margin-top:-1px;color:var(--navy)}
.pp-pts .ic svg{display:block;width:26px;height:26px}
.pp-pts .ic::after{content:"";position:absolute;right:-3px;top:-2px;width:7px;height:7px;border-radius:50%;background:var(--red)}
.pp-pts b{display:block;font:650 17px/1.35 var(--sans);letter-spacing:.008em;color:var(--navy);margin:0 0 5px;text-wrap:balance}
.pp-pts span{display:block;font-size:15.5px;line-height:1.6;letter-spacing:.008em;color:var(--body);text-wrap:pretty}
.pp-more{color:var(--red);font-weight:inherit;text-decoration:underline;text-decoration-thickness:1.5px;text-underline-offset:3px;white-space:nowrap}
.pp-more:hover{color:#b70e15}
/* hero illustration: a fixed 660x250 canvas scaled to the column (--hk set in JS) */
.pp-side{grid-area:side;width:min(100%,800px);display:grid;margin-top:clamp(26px,2.6vw,34px)}
.hv{position:relative;height:calc(250px * var(--hk,1))}
.hv-c{position:absolute;left:0;top:0;width:660px;height:250px;transform:scale(var(--hk,1));transform-origin:0 0}
.hv-c > *{position:absolute}
.hs{width:168px;transform:rotate(var(--r))}
.hs .ps-in{aspect-ratio:4/5}
.hs0{left:8px;top:22px}.hs1{left:164px;top:0;z-index:1}.hs2{left:322px;top:26px}
.hm{opacity:0;z-index:3;width:252px;animation:ppPop .55s cubic-bezier(.25,1.5,.45,1) var(--d,0ms) both}
.hm0{left:404px;top:6px;--r:3deg}.hm1{left:400px;top:112px;--r:-2deg}
.hb{left:236px;top:150px;z-index:4;width:92px;height:92px;border-radius:50%;display:grid;place-items:center;align-content:center;gap:2px;background:#fff;color:var(--red);--r:-14deg;
  box-shadow:inset 0 0 0 4px #fff,inset 0 0 0 6px var(--red),0 14px 30px -12px rgba(5,24,63,.45);opacity:0;animation:ppSt .5s cubic-bezier(.3,1.4,.5,1) 2.9s both}
.hb svg{width:24px;height:24px}
.hb b{font:800 12.5px/1 var(--sans);letter-spacing:.1em;text-transform:uppercase}
.hpm{left:-22px;top:-30px;width:118px;z-index:2;transform:rotate(-12deg);opacity:.9;color:var(--red)}
@media (prefers-reduced-motion:reduce){.hm,.hb{animation:none;opacity:1;transform:rotate(var(--r))}}
.pf{position:relative;border-radius:28px;padding:clamp(26px,2.8vw,40px);color:var(--navy);scroll-margin-top:16px;background:#fff;box-shadow:0 0 0 1px var(--line),0 30px 60px -36px rgba(3,14,38,.35)}
.pf h2{margin:0;font:700 clamp(24px,2.05vw,28.4px)/1.2 var(--sans);letter-spacing:-.015em;color:var(--navy);text-wrap:wrap}
.pf h2 i{font-style:normal;color:var(--red)}
.pf h2 .rd{font-style:normal;color:var(--red)}
.pf h2 .dt{display:inline-block;width:.22em;height:.22em;margin-left:.06em;border-radius:50%;background:var(--red);vertical-align:baseline}
.pf-prog{display:flex;align-items:center;gap:12px;margin:16px 0 22px;font:700 13px/1 var(--sans);color:var(--muted)}
.pf-prog span{white-space:nowrap}
.pf-prog i{position:relative;flex:1;height:6px;border-radius:3px;background:rgba(5,24,63,.1);overflow:hidden}
.pf-prog i::after{content:"";position:absolute;left:0;top:0;bottom:0;width:50%;border-radius:3px;background:var(--red);transition:width .45s ease}
.pf[data-step="2"] .pf-prog i::after{width:100%}
.pf[data-step="1"] .st2,.pf[data-step="2"] .st1{display:none}
.pf[data-step="1"] .s2t,.pf[data-step="2"] .s1t{display:none}
.pf fieldset{border:0;padding:0;margin:0;min-width:0}
.pf legend{font:700 18px/1.3 var(--sans);color:var(--navy);padding:0;margin-bottom:12px}
.pf legend small{font:500 14px var(--sans);color:var(--muted);margin-left:6px;white-space:nowrap;display:inline-block}
@media (max-width:420px){.pf legend small{display:block;margin:4px 0 0}}
.pf-tiles{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.pf-tile{all:unset;box-sizing:border-box;cursor:pointer;display:grid;grid-template-columns:30px minmax(0,1fr) 16px;gap:12px;align-items:center;min-height:62px;padding:12px 14px 12px 16px;border-radius:14px;background:#fff;color:var(--navy);font:650 15.5px/1.25 var(--sans);box-shadow:inset 0 0 0 1px var(--line);transition:box-shadow .15s}
.pf-tile > svg:first-child{width:28px;height:28px}
.pf-tile .chv{width:16px;height:16px;color:var(--red);transition:transform .15s}
.pf-tile:hover{box-shadow:inset 0 0 0 1.5px var(--navy)}
.pf-tile:hover .chv{transform:translateX(3px)}
.pf-tile:focus-visible{outline:2px solid var(--navy);outline-offset:2px}
.pf-tile[aria-pressed="true"]{box-shadow:inset 0 0 0 2px var(--navy)}
.pf-chosen{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:22px;padding:8px 8px 8px 14px;border-radius:14px;background:#fff;box-shadow:inset 0 0 0 1px var(--line)}
.pf-chosen span{display:flex;align-items:center;gap:10px;font:700 15.5px/1.2 var(--sans)}
.pf-chosen svg{width:24px;height:24px}
.pf-chosen button{all:unset;cursor:pointer;font:700 13px/1 var(--sans);padding:9px 13px;border-radius:999px;background:#fff;color:var(--navy);box-shadow:inset 0 0 0 1px var(--line)}
.pf-chosen button:hover,.pf-chosen button:focus-visible{background:var(--navy);color:#fff}
.pf-pills{display:flex;flex-wrap:wrap;gap:7px}
.pf-pill{all:unset;box-sizing:border-box;cursor:pointer;display:inline-flex;align-items:center;gap:7px;min-height:40px;padding:0 15px;border-radius:999px;background:#fff;box-shadow:inset 0 0 0 1px var(--line);color:var(--ink);font:600 14px/1 var(--sans);transition:box-shadow .15s}
.pf-pill:hover{box-shadow:inset 0 0 0 1.5px var(--navy)}
.pf-pill:focus-visible{outline:2px solid var(--navy);outline-offset:2px}
.pf-pill[aria-pressed="true"]{background:var(--navy);color:#fff;box-shadow:none}
.pf-pill[aria-pressed="true"]::before{content:"";width:6px;height:6px;border-radius:50%;background:var(--red)}
.pf input[type=text],.pf input[type=email]{width:100%;box-sizing:border-box;min-height:50px;padding:0 16px;border:0;border-radius:13px;background:#fff;box-shadow:inset 0 0 0 1px var(--line);font:500 15.5px var(--sans);color:var(--ink)}
.pf input::placeholder{color:#9aa0ab}
.pf input:focus{outline:none;background:#fff;box-shadow:inset 0 0 0 2px var(--navy)}
.pf input[aria-invalid=true]{box-shadow:inset 0 0 0 2px var(--red)}
.pf-other{margin-bottom:18px}
.pf-fields{display:grid;grid-template-columns:1fr 1fr;gap:14px 10px;margin-top:22px}
.pf-f{display:grid;gap:7px;min-width:0}
.pf-f > span{font:650 14px/1.2 var(--sans);letter-spacing:.005em;color:var(--navy);padding-left:2px}
.pf-fields .w{grid-column:1/-1}
.pf-sub{width:100%;margin-top:18px;display:flex;align-items:center;justify-content:space-between;gap:12px;border:0;cursor:pointer;background:var(--red);color:#fff;font:700 16.5px/1 var(--sans);padding:9px 9px 9px 24px;border-radius:999px;box-shadow:0 12px 26px -12px rgba(218,18,26,.75)}
.pf-sub i{width:38px;height:38px;border-radius:50%;background:rgba(255,255,255,.2);display:grid;place-items:center;transition:transform .2s}
.pf-sub i svg{width:18px;height:18px}
.pf-sub:hover{background:#b70e15}
.pf-sub{line-height:1.25;text-wrap:balance;text-align:left}   /* a long label (the Spanish one on phones) breaks into two even lines */
.pf-sub:hover i{transform:translateX(3px)}
.pf .pf-tr{margin-top:16px}
.pf-hint{display:block;margin-top:12px;font:700 14px/1.3 var(--sans);color:var(--red);text-align:center}
.pf-hint:empty{display:none}
.pf-done h2{font-size:clamp(24px,2vw,28px)}
.pf-done p{margin:14px 0 0;font-size:16.5px;line-height:1.6;color:var(--body)}
/* shared: red button, trust row */
.pf-go{display:inline-flex;align-items:center;justify-content:space-between;gap:18px;border:0;cursor:pointer;text-decoration:none;white-space:nowrap;background:var(--red);color:#fff;font:700 16.5px/1 var(--sans);padding:9px 9px 9px 24px;border-radius:999px;box-shadow:0 12px 26px -12px rgba(218,18,26,.75)}
.pf-go i{width:38px;height:38px;border-radius:50%;background:rgba(255,255,255,.2);display:grid;place-items:center;transition:transform .2s}
.pf-go i svg{width:18px;height:18px}
.pf-go:hover{background:#b70e15}
.pf-go:hover i{transform:translateX(3px)}
.pf-tr{display:flex;justify-content:center;flex-wrap:wrap;gap:6px 18px;list-style:none;margin:12px 0 0;padding:0}
.pf-tr li{display:inline-flex;align-items:center;gap:6px;font:600 12.5px/1 var(--sans);color:#8a8f99}
.pf-tr svg{width:16px;height:16px;color:#a3a7af}
.pp-h2{margin:0 auto;max-width:24ch;text-align:center;font:550 clamp(40px,4.6vw,66px)/1 var(--serif);color:var(--navy);text-wrap:balance}
.pp-h2 i{font-style:normal;color:var(--red)}
.pp-go{display:grid;justify-items:center;margin-top:clamp(44px,5vw,72px)}
/* 2 the case, one benefit per band: beige, white, beige, white, beige; the scenes sit straight on the band */
.pp-what{padding:clamp(56px,6vw,96px) 0 clamp(36px,4vw,56px)}
.prb{padding:clamp(56px,6.4vw,104px) 0;overflow-x:clip}
.prb.bg{background:#f6f3ee}
.pr{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:clamp(32px,5.4vw,96px);align-items:center;max-width:1200px}
.pr.rev .pr-st{order:2}
.pr-st{position:relative}
.pr-tx .n{display:inline-grid;place-items:center;width:44px;height:44px;border-radius:50%;background:var(--red);color:#fff;font:800 16px/1 var(--sans)}
.pr-tx h3{margin:20px 0 0;font:700 clamp(26px,2.4vw,34px)/1.15 var(--sans);letter-spacing:-.02em;color:var(--navy);text-wrap:balance}
.pr-tx p{margin:14px 0 0;max-width:32rem;font-size:18px;line-height:1.55;color:var(--body)}
.pr-pts{list-style:none;margin:22px 0 0;padding:0;display:grid;gap:11px;max-width:32rem}
.pr-pts li{display:grid;grid-template-columns:22px minmax(0,1fr);gap:12px;align-items:start;font:500 16.5px/1.45 var(--sans);color:var(--ink)}
.pr-pts li::before{content:"";width:22px;height:22px;margin-top:1px;border-radius:50%;background:var(--red) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='white' stroke-width='3.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M20 6 9 17l-5-5'/%3E%3C/svg%3E") center/12px no-repeat}
.pr-tx .pf-go{margin-top:30px}
/* scene pieces re-lit for a light background */
.pr-st .cv .g,.pr-st .cv .rs,.pr-st .cv .rv,.pr-st .cv .nt,.pr-st .cv .ml,.pr-st .ps-lst,.pr-st .ps-stk{box-shadow:0 0 0 1px rgba(5,24,63,.08),0 18px 36px -18px rgba(5,24,63,.4)}
.pr-st .cv2 .fu{box-shadow:0 18px 36px -18px rgba(5,24,63,.55)}
.pr-st .cv2 .bk{box-shadow:inset 0 0 0 4px #fff,inset 0 0 0 7px var(--red),0 14px 30px -12px rgba(5,24,63,.45)}
.pr-st .cv1 .fill{box-shadow:0 8px 16px -8px rgba(218,18,26,.6)}
.pr-st .cv4 .gr path{stroke:rgba(5,24,63,.16)}
.pr-st .cv4 .ln path:last-child{stroke:var(--red)}
.pr-st .cv4 stop{stop-color:#da121a}
.pr-st .cv4 stop:first-child{stop-opacity:.14}
.pr-st .cv4 .mx{color:var(--muted)}
.pr-st .cv4 .mk{box-shadow:0 0 0 1px rgba(5,24,63,.1),0 6px 14px -6px rgba(5,24,63,.5)}
.pr-st .cv4 .end{background:var(--red);box-shadow:0 0 0 5px rgba(218,18,26,.18)}
.pr-st .cv4 .end i{border-color:var(--red)}
.pr-st .cv4 .tag{box-shadow:0 0 0 1px rgba(5,24,63,.08),0 10px 20px -10px rgba(5,24,63,.45)}
.pr-st .cv5 .go{filter:drop-shadow(0 12px 16px rgba(218,18,26,.3))}
.pr-st .cv5 .go path{fill:var(--red)}
.pr-st .cv5 .ck{box-shadow:none}
.prb:not(.bg) .pr-st .cv1 .slot{border-color:#d8d3c9}
.pp-sc{visibility:hidden}
.pp-sc.on{visibility:visible}
.cvw{position:relative;height:var(--ch,300px)}
.cv{position:absolute;left:var(--x,0px);top:0;width:600px;height:300px;transform:scale(var(--k,1));transform-origin:0 0}
.nw .cv{width:400px;height:340px}
.cv > *{position:absolute}
/* animation engine: .a elements play when their scene is on; --d = delay, --r = tilt */
.pp-sc .a{opacity:0}
.pp-sc.on .a{animation:ppPop .55s cubic-bezier(.25,1.5,.45,1) var(--d,0ms) both}
.pp-sc.on .a.up{animation:ppUp .6s cubic-bezier(.2,.9,.3,1.1) var(--d,0ms) both}
.pp-sc.on .a.fd{animation:ppFd .45s ease var(--d,0ms) both}
.pp-sc.on .a.st{animation:ppSt .5s cubic-bezier(.3,1.4,.5,1) var(--d,0ms) both}
.pp-sc.on .a.dn{animation:ppDn .55s cubic-bezier(.2,.9,.3,1.1) var(--d,0ms) both}
@keyframes ppPop{from{opacity:0;transform:scale(1.3) rotate(var(--r,0deg))}to{opacity:1;transform:scale(1) rotate(var(--r,0deg))}}
@keyframes ppUp{from{opacity:0;transform:translateY(24px) rotate(var(--r,0deg))}to{opacity:1;transform:translateY(0) rotate(var(--r,0deg))}}
@keyframes ppFd{from{opacity:0}to{opacity:1}}
@keyframes ppSt{0%{opacity:0;transform:scale(2.1) rotate(var(--r,0deg))}60%{opacity:1;transform:scale(.93) rotate(var(--r,0deg))}100%{opacity:1;transform:scale(1) rotate(var(--r,0deg))}}
@keyframes ppDn{from{opacity:0;transform:translateY(-26px)}to{opacity:1;transform:none}}
@keyframes ppLit{from{background:rgba(255,255,255,.16);color:#fff}to{background:#fff;color:var(--navy)}}
.pop{animation:psPop .45s cubic-bezier(.3,1.7,.5,1)}
.pwho{font-style:normal}
.cv .card,.cv .g,.cv .rs,.cv .rv,.cv .nt,.cv .ml{background:#fff;box-shadow:0 0 0 3px #fff,0 18px 34px -16px rgba(60,0,0,.6)}
/* 1 visibility */
.cv1 .g{top:30px;width:178px;padding:7px;border-radius:14px;color:var(--navy)}
.cv1 .g0{left:10px;--r:-4deg}.cv1 .g1{left:211px;top:10px}.cv1 .g2{left:412px;--r:4deg}
.cv1 .gi{position:relative;display:block;height:98px;border-radius:9px;overflow:hidden;background:#ddd}
.cv1 .gi img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.cv1 .gi b{position:absolute;left:6px;top:6px;font:800 10px/1 var(--sans);letter-spacing:.05em;padding:5px 7px;border-radius:999px;background:#fff}
.cv1 .gt{display:block;margin:9px 4px 8px;font:700 12.5px/1.3 var(--sans)}
.cv1 .gl{display:block;height:6px;margin:0 4px 5px;border-radius:3px;background:#eceae5}.cv1 .gl.s{width:58%}
.cv1 .slot{position:relative;display:grid;place-items:center;height:40px;margin-top:9px;border-radius:10px;border:1.5px dashed #d8d3c9;color:#a29d92;font:700 11px/1 var(--sans)}
.cv1 .fill{position:absolute;inset:-1.5px;display:flex;align-items:center;justify-content:center;gap:6px;border-radius:10px;background:var(--red);color:#fff;font:700 12px/1 var(--sans);white-space:nowrap;box-shadow:0 8px 16px -8px rgba(60,0,0,.7)}
.cv1 .fill svg{width:13px;height:13px;flex:none}
.nw .cv1 .g{width:124px;top:46px;padding:6px}.nw .cv1 .g0{left:2px}.nw .cv1 .g1{left:138px;top:24px}.nw .cv1 .g2{left:274px}
.nw .cv1 .gi{height:118px}.nw .cv1 .gt{font-size:11px;min-height:43px}.nw .cv1 .gl.s{display:none}.nw .cv1 .fill{font-size:10.5px;gap:4px}.nw .cv1 .fill svg{display:none}
/* 2 clients + follow-up */
.cv2 .ps-lst{left:14px;top:10px;width:214px;--r:-3deg}
.cv2 .ps-nm{font-size:22px}
.cv2 .ps-badge{visibility:visible}.cv2 .ps-badge:empty{visibility:hidden}
.cv2 .ps-stk{width:292px}
.cv2 .m0{left:272px;top:0;--r:3deg}.cv2 .m1{left:292px;top:72px;--r:-2deg}.cv2 .m2{left:268px;top:144px;--r:2deg}
.cv2 .fu{left:300px;top:220px;width:278px;--r:-2deg;padding:10px 13px 11px;border-radius:16px;background:var(--navy);color:#fff;box-shadow:0 0 0 3px #fff,0 14px 30px -10px rgba(50,0,0,.55)}
.cv2 .fu small{display:flex;align-items:center;gap:6px;font:700 10.5px/1 var(--sans);color:#ffb3b6;margin-bottom:5px}
.cv2 .fu small svg{width:12px;height:12px}
.cv2 .fu p{margin:0;font-size:13px;line-height:1.35;color:#fff}
.cv2 .bk{left:128px;top:40px;--r:-14deg;width:100px;height:100px;border-radius:50%;display:grid;place-items:center;align-content:center;gap:3px;background:#fff;color:var(--red);box-shadow:inset 0 0 0 4px #fff,inset 0 0 0 7px var(--red),0 14px 30px -8px rgba(60,0,0,.6)}
.cv2 .bk svg{width:26px;height:26px}
.cv2 .bk b{font:800 14px/1 var(--sans);letter-spacing:.1em;text-transform:uppercase}
.nw .cv2 .ps-lst{left:0;top:8px;width:180px}.nw .cv2 .ps-nm{font-size:19px}
.nw .cv2 .ps-stk{width:236px}.nw .cv2 .m0{left:162px;top:0}.nw .cv2 .m1{left:170px;top:78px}.nw .cv2 .m2{left:158px;top:156px}
.nw .cv2 .fu{left:168px;top:240px;width:228px}.nw .cv2 .bk{left:96px;top:34px;width:88px;height:88px}
/* 3 reviews */
.cv3 .rs{left:10px;top:24px;width:198px;padding:16px 16px 18px;border-radius:16px;--r:-3deg;display:grid;gap:8px}
.cv3 .rl{font:700 11px/1 var(--sans);color:var(--ps-muted);letter-spacing:.02em}
.cv3 .rn{font:550 23px/1.05 var(--serif);color:var(--navy)}
.cv3 .rst{display:flex;gap:2px;color:#f5b301}
.cv3 .rst svg{width:28px;height:28px;display:block}
.cv3 .rc{justify-self:start;margin-top:4px;font:800 12px/1 var(--sans);color:#fff;background:var(--red);padding:7px 11px;border-radius:999px}
.cv3 .rv{left:236px;width:344px;display:grid;grid-template-columns:36px minmax(0,1fr);gap:10px;align-items:start;padding:11px 14px 12px;border-radius:16px}
.cv3 .r0{top:6px;--r:2deg}.cv3 .r1{top:100px;--r:-1.5deg}.cv3 .r2{top:194px;--r:1.5deg}
.cv3 .rv img{width:36px;height:36px;border-radius:50%;object-fit:cover}
.cv3 .rv b{display:flex;align-items:center;gap:8px;font:700 12.5px/1 var(--sans);color:var(--navy)}
.cv3 .rv i{display:flex;color:#f5b301}.cv3 .rv i svg{width:12px;height:12px}
.cv3 .rv p{margin:5px 0 0;font-size:13px;line-height:1.35;color:var(--ps-ink)}
.nw .cv3 .rs{left:0;top:0;width:400px;--r:0deg;display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;padding:12px 14px}
.nw .cv3 .rl{width:100%}.nw .cv3 .rn{font-size:20px}.nw .cv3 .rst svg{width:20px;height:20px}.nw .cv3 .rc{margin:0 0 0 auto}
.nw .cv3 .rv{left:6px;width:388px}.nw .cv3 .r0{top:92px}.nw .cv3 .r1{top:176px}.nw .cv3 .r2{top:260px}
/* 4 growth: an exponential traffic line drawing itself, a new guide each month */
.cv4 .ch,.cv4 .ln{left:0;top:0;height:100%}
.cv4 .ch{width:100%}
.cv4 svg{display:block;width:600px;height:300px}
.nw .cv4 svg{width:400px;height:340px}
.cv4 .gr path{stroke:rgba(255,255,255,.18);stroke-width:1;vector-effect:non-scaling-stroke;stroke-dasharray:4 5}
.cv4 .ln{width:0;overflow:hidden}
.pp-sc.on .cv4 .ln{animation:ppWipe var(--t,3s) linear var(--d,0ms) both}
@keyframes ppWipe{from{width:0}to{width:100%}}
.cv4 .mk{z-index:2;width:20px;height:20px;margin:-10px 0 0 -10px;border-radius:5px;background:#fff;box-shadow:0 6px 14px -6px rgba(60,0,0,.7);display:grid;align-items:end;padding:4px}
.cv4 .mk i{display:block;height:4px;border-radius:2px;background:var(--red)}
.cv4 .mx{top:91%;transform:translateX(-50%);font:700 11px/1 var(--sans);color:rgba(255,255,255,.75);white-space:nowrap}
.cv4 .end{width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;background:#fff;box-shadow:0 0 0 5px rgba(255,255,255,.28)}
.cv4 .end i{position:absolute;inset:-5px;border-radius:50%;border:2px solid #fff}
.pp-sc.on .cv4 .end i{animation:ppRing 1.4s ease-out calc(var(--d,0ms) + 300ms) infinite}
@keyframes ppRing{from{transform:scale(1);opacity:.9}to{transform:scale(2.6);opacity:0}}
.cv4 .tag{right:40px;top:4%;display:flex;align-items:center;gap:6px;padding:8px 12px;border-radius:999px;background:#fff;color:var(--navy);font:800 12.5px/1 var(--sans);box-shadow:0 10px 20px -10px rgba(60,0,0,.7)}
.cv4 .tag svg{width:15px;height:15px;color:var(--red)}
.nw .cv4 .tag{right:30px;top:2%}.nw .cv4 .mx{font-size:10px}
/* 5 numbers */
.cv5 .nt{left:30px;top:0;width:320px;display:grid;grid-template-columns:36px minmax(0,1fr) auto;gap:10px;align-items:center;padding:9px 12px;border-radius:14px}
.cv5 .nl{position:relative;width:36px;height:36px;border-radius:10px;background:var(--navy);color:#fff;font:550 21px/36px var(--serif);text-align:center}
.cv5 .nl i{position:absolute;right:7px;bottom:9px;width:5px;height:5px;border-radius:50%;background:var(--red)}
.cv5 .nt b{display:block;font:700 13px/1.2 var(--sans);color:var(--navy)}
.cv5 .nt small{display:block;font:500 11.5px/1.3 var(--sans);color:var(--ps-muted)}
.cv5 .nt em{font:600 11px/1 var(--sans);font-style:normal;color:var(--ps-muted)}
.cv5 .ml{left:10px;top:66px;width:400px;padding:14px 18px 14px;border-radius:16px;--r:-1.5deg;display:grid}
.cv5 .mh{display:flex;align-items:center;gap:10px}.cv5 .mh small{font:600 11px/1 var(--sans);color:var(--ps-muted)}
.cv5 .mt{margin:10px 0 6px;font:550 22px/1 var(--serif);color:var(--navy)}.cv5 .mt i{font-style:normal;color:var(--red)}
.cv5 .mr{display:flex;justify-content:space-between;gap:12px;padding:8px 0;border-top:1px solid #eeece8;font:500 12.5px/1.2 var(--sans);color:var(--ps-soft)}
.cv5 .mr b{filter:blur(4.5px);font-weight:800;color:var(--navy)}.cv5 .mr:last-child b{color:var(--red)}
.cv5 .ck{left:250px;top:262px;display:flex;align-items:center;gap:6px;padding:8px 12px;border-radius:999px;background:var(--navy);color:#fff;font:700 12px/1 var(--sans);box-shadow:0 0 0 3px #fff;white-space:nowrap}
.cv5 .ck svg{width:14px;height:14px}
.cv5 .pm5{left:302px;top:58px;width:126px;--r:-12deg;color:var(--red)}
.nw .cv5 .nt{left:20px;width:360px}.nw .cv5 .ml{left:0;width:400px;top:70px}.nw .cv5 .ck{left:0;top:300px}.nw .cv5 .pm5{left:290px;top:62px;width:112px}
.cv5 .go{left:440px;top:100px;width:150px;height:94px;display:block;pointer-events:auto;filter:drop-shadow(0 14px 18px rgba(60,0,0,.45))}
.cv5 .go svg{display:block;width:100%;height:100%}
.pp-sc.on .cv5 .go svg{animation:ppNudge 1s ease-in-out calc(var(--d,0ms) + 550ms) infinite}
@keyframes ppNudge{0%,100%{transform:translateX(0)}50%{transform:translateX(12px)}}
.nw .cv5 .ml{width:316px}.nw .cv5 .pm5{left:214px}.nw .cv5 .go{left:300px;top:196px;width:104px;height:64px;--r:90deg}
@media (prefers-reduced-motion:reduce){.pp-sc .a,.pp-sc.on .a{animation:none !important;opacity:1}.pp-sc.on .cv4 .ln{animation:none;width:100%}.pp-sc.on .cv4 .end i,.pp-sc.on .cv5 .go svg{animation:none}}
/* 3 how it works */
.pp-how{padding:clamp(88px,9vw,144px) 0 clamp(72px,8vw,120px)}
.pp-steps{list-style:none;padding:0;margin:clamp(44px,5vw,72px) auto 0;max-width:1120px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(28px,3.4vw,56px);counter-reset:s}
.pp-steps li{position:relative;display:grid;gap:10px;align-content:start}
.pp-steps li::before{counter-increment:s;content:counter(s);display:grid;place-items:center;width:52px;height:52px;border-radius:50%;background:var(--red);color:#fff;font:800 20px/1 var(--sans);margin-bottom:10px;box-shadow:0 10px 22px -10px rgba(218,18,26,.7)}
.pp-steps li:not(:last-child)::after{content:"";position:absolute;left:68px;right:calc(-1 * clamp(28px,3.4vw,56px) + 14px);top:26px;border-top:2px dashed rgba(5,24,63,.2)}
.pp-steps b{font:700 22px/1.25 var(--sans);letter-spacing:-.015em;color:var(--navy)}
.pp-steps span{font-size:16.5px;line-height:1.55;color:var(--body)}
/* 4 faqs: grey, 2 x 3, open */
.pp-faq{background:#f4f4f2;padding:clamp(64px,7vw,112px) 0}
.pp-faq .g{display:grid;grid-template-columns:1fr 1fr;gap:clamp(32px,3.4vw,48px) clamp(40px,5vw,88px);max-width:1120px;margin:clamp(40px,4.4vw,64px) auto 0}
.pp-faq .q{padding-top:22px;border-top:1px solid rgba(5,24,63,.16)}
.pp-faq h3{margin:0;font:650 20px/1.3 var(--sans);letter-spacing:-.01em;color:var(--navy);text-wrap:balance}
.pp-faq p{margin:10px 0 0;font-size:16px;line-height:1.6;color:#5f6570}
.pp-faq p b{color:var(--ink);font-weight:600}
/* 5 last call strip */
.pp-last{padding:clamp(64px,7vw,112px) 0 clamp(56px,6vw,88px)}
.pp-last .pp-in{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:28px clamp(40px,5vw,88px);align-items:center}
.pp-last h2{margin:0;max-width:24ch;font:550 clamp(38px,4.2vw,60px)/1 var(--serif);color:var(--navy);text-wrap:balance}
.pp-last h2 i{font-style:normal;color:var(--red)}
.pp-last p{margin:16px 0 0;max-width:38rem;font-size:18px;line-height:1.55;color:var(--body)}
.pp-cl{position:relative;display:grid;justify-items:center;gap:4px;padding-top:18px}
.cl-pm{position:absolute;width:104px;right:-4px;top:-70px;transform:rotate(-12deg);opacity:.9;color:var(--red)}
.pp-acts{display:grid;grid-template-columns:auto auto;gap:12px}
.pp-acts .pf-go{font-size:16px}
.pp-up{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:9px 9px 9px 24px;white-space:nowrap;border-radius:999px;box-shadow:inset 0 0 0 1.5px var(--navy);color:var(--navy);font:700 15px/1 var(--sans);text-decoration:none}
.pp-up i{width:38px;height:38px;border-radius:50%;background:rgba(5,24,63,.08);display:grid;place-items:center}
.pp-up i svg{width:18px;height:18px}
.pp-up:hover{background:var(--navy);color:#fff}
.pp-up:hover i{background:rgba(255,255,255,.16)}
.pp-foot{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:20px 0 18px;border-top:1px solid var(--line);font-size:13.5px;color:var(--muted)}
.pp-foot a{color:var(--muted);text-decoration:none}
.pp-foot a + a{margin-left:18px}
/* the button that follows you once the opt-in box is off screen */
.pp-float{position:fixed;left:50%;bottom:18px;z-index:60;transform:translate(-50%,160%);transition:transform .4s cubic-bezier(.2,.9,.3,1.1);box-shadow:0 18px 40px -12px rgba(120,0,0,.55)}
.pp-float.on{transform:translate(-50%,0)}
@media (max-width:1140px){.pr{grid-template-columns:1fr 1fr}}
@media (max-width:960px){.pp-hero .pp-in{width:calc(100% - 64px)}
  
  .pr{grid-template-columns:1fr;gap:26px}.pr.rev .pr-st{order:0}.pr-tx{max-width:36rem}
  .pp-steps{grid-template-columns:1fr;max-width:34rem}.pp-steps li:not(:last-child)::after{display:none}
  .pp-faq .g{grid-template-columns:1fr}.pp-last .pp-in{grid-template-columns:1fr}.pp-cl{justify-self:start;justify-items:start}.pp-cl .pf-tr{justify-content:flex-start}}
@media (max-width:640px){.pp-in{width:calc(100% - 32px)}
  .pp-copy h1{font-size:36px}.pp-pts{grid-template-columns:1fr !important}.pp-pts li,.pp-pts li:nth-child(5){grid-column:auto}.pp-card{padding:10px 26px 10px 0}.pp-hero .pp-in{width:calc(100% - 32px)}.pc-tilt{--rx:8deg;--ry:-12deg}.pc-back{transform:translateZ(-60px) translate(22px,18px) rotateZ(6deg)}.pp-pts{grid-template-columns:1fr;gap:24px;margin-top:34px;width:100%}.pp-copy{width:100%}.pp-band{height:110px;min-height:0}.pp-sub{font-size:16.6px}.pp-pts b{font-size:16.5px}.pp-pts span{font-size:15px}
  .pf{padding:24px 16px 22px;border-radius:22px}.pf-tile{grid-template-columns:26px minmax(0,1fr);gap:10px;padding:10px 12px;font-size:14.5px;min-height:58px}.pf-tile > svg:first-child{width:26px;height:26px}.pf-tile .chv{display:none}
  .pf-fields{grid-template-columns:1fr}.pf-sub{font-size:15px;padding-left:18px}
  .pr-tx p{font-size:16.5px}.pr-pts li{font-size:15.5px}
  .pp-cl{justify-self:stretch}.cl-pm{width:96px;right:-6px;top:-52px}.pp-acts{grid-template-columns:1fr;width:100%}.pp-acts .pf-go{order:-1}.pf-go{font-size:15px;padding-left:18px;gap:8px}.pf-go i{width:34px;height:34px}
  .pp-float{width:calc(100% - 32px);bottom:12px}}
</style>""".replace("TOPO_RED", topo("#ef4a51")).replace("TOPO_NAVY", topo("#1d3b78"))

FORM_JS = r"""<script>(function(){
if(/[?&]align=right/.test(location.search))document.documentElement.classList.add("pp-ar");
document.querySelectorAll(".pv-sw").forEach(function(sw){sw.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;
 sw.querySelectorAll("button").forEach(function(x){x.setAttribute("aria-pressed",x===b)});
 if(b.dataset.h)document.getElementById("pp-h1").innerHTML=b.dataset.h;
 if(b.dataset.img){var im=document.querySelector(".pp-band > img");im.src=b.dataset.img;im.style.objectPosition=b.dataset.pos}})});
var HV=document.querySelector(".hv");function hk(){if(HV)HV.style.setProperty("--hk",Math.min(1,HV.clientWidth/660))}hk();addEventListener("resize",hk);
var S={type:"",areas:[]},box=document.getElementById("get-numbers"),f=document.getElementById("pf"),hint=document.getElementById("hint");
var WHO={hotel:"hotel",tours:"tour",boat:"boat charter",fish:"charter",trans:"transfer service",re:"agency",other:"business"},
 IMG={any:"brick-street-in-casco-viejo-lined-12085bc2-hero-960.webp",hotel:"string-lights-hang-between-colonial-style-2564872-gallery.webp",tours:"boquete-coffee-farm-tour-the-complete-7761601-hero-960.webp",boat:"a-green-roofed-boat-crosses-turquoise-30826587-wide.webp",fish:"a-green-roofed-boat-crosses-turquoise-30826587-wide.webp"},
 MS={hotel:["Hi! Do you have a double room for 14–17 January?","Is breakfast included? We're two adults.","¡Hola! ¿Tienen habitación para este fin de semana?"],tours:["Hi! Do you have space for two on Saturday?","Is pickup from town included?","¡Hola! ¿Hay tour mañana para cuatro?"],
  boat:["Hi! Is the boat free on Sunday? We're six.","How long is the ride to the islands?","¿Tienen lancha para San Blas el domingo?"],
  any:["Hi! Are you available this Saturday?","How much is it for two people?","¡Hola! ¿Tienen disponibilidad el domingo?"]};MS.fish=MS.boat;
/* picking a business type also personalises the scenes further down */
function pers(v){document.querySelectorAll(".pwho").forEach(function(e){e.textContent=WHO[v]||"business"});
 var im=document.getElementById("c2-img");if(im)im.src="/images/v2/"+(IMG[v]||IMG.any);
 var m=MS[v]||MS.any;document.querySelectorAll(".c2-m").forEach(function(e,k){e.innerHTML=m[k]})}
function step(n){box.dataset.step=n;hint.textContent=""}
f.querySelectorAll(".pf-tile").forEach(function(t){t.addEventListener("click",function(){
 S.type=t.dataset.v;f.querySelectorAll(".pf-tile").forEach(function(x){x.setAttribute("aria-pressed",x===t)});
 document.getElementById("pf-picked").innerHTML=t.firstElementChild.outerHTML+t.dataset.l;
 document.getElementById("o-type").hidden=S.type!=="other";pers(S.type);step(2);
 setTimeout(function(){(S.type==="other"?document.getElementById("type-other"):f.querySelector(".pf-pill")).focus({preventScroll:true})},60)})});
f.addEventListener("input",function(e){if(e.target.hasAttribute("aria-invalid")){e.target.removeAttribute("aria-invalid");hint.textContent=""}});
document.getElementById("pf-back").addEventListener("click",function(){step(1);setTimeout(function(){var t=f.querySelector('.pf-tile[aria-pressed="true"]');t&&t.focus()},30)});
f.addEventListener("click",function(e){var b=e.target.closest(".pf-pill");if(!b)return;var v=b.dataset.v,on=S.areas.indexOf(v)>-1;
 if(v==="all")S.areas=on?[]:["all"];else{S.areas=S.areas.filter(function(x){return x!=="all"&&x!==v});if(!on)S.areas.push(v)}
 f.querySelectorAll(".pf-pill").forEach(function(x){x.setAttribute("aria-pressed",S.areas.indexOf(x.dataset.v)>-1)});hint.textContent=""});
f.addEventListener("submit",function(e){e.preventDefault();var em=document.getElementById("f-email").value.trim();
 function bad(id,msg){hint.textContent=msg;if(!id)return;var x=document.getElementById(id);x.setAttribute("aria-invalid","true");x.focus()}
 f.querySelectorAll("[aria-invalid]").forEach(function(x){x.removeAttribute("aria-invalid")});
 var oth=document.getElementById("type-other"),nm=document.getElementById("f-name"),bz=document.getElementById("f-biz");
 if(S.type==="other"&&!oth.value.trim())return bad("type-other",T.other);
 if(!S.areas.length)return bad(null,T.areas);
 if(!nm.value.trim())return bad("f-name",T.name);
 if(!bz.value.trim())return bad("f-biz",T.biz);
 if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(em))return bad("f-email",T.email);
 /* Netlify Forms: the form is registered at deploy from this page's HTML (name="partner-numbers");
    submissions show up under Forms in the Netlify dashboard. Locally there is no Netlify, so the send is skipped. */
 var t=f.querySelector('.pf-tile[aria-pressed="true"]');
 document.getElementById("h-type").value=t?t.dataset.l:S.type;
 document.getElementById("h-areas").value=S.areas.map(function(v){var p=f.querySelector('.pf-pill[data-v="'+v+'"]');return p?p.textContent:v}).join(", ");
 document.getElementById("h-page").value=location.pathname+location.search;
 var btn=f.querySelector(".pf-sub");
 function done(){f.hidden=true;var d=document.getElementById("pf-done");d.hidden=false;document.getElementById("d-mail").textContent=em;
  if(window.gtag)gtag("event","generate_lead",{form_name:"partner-numbers",business_type:document.getElementById("h-type").value})}
 var body=new URLSearchParams(new FormData(f)).toString();
 if(/^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname)){console.log("[partner-numbers] would send:",body);done();return}
 btn.disabled=true;hint.textContent=T.sending;
 fetch("/",{method:"POST",headers:{"Content-Type":"application/x-www-form-urlencoded"},body:body})
  .then(function(r){if(!r.ok)throw r;hint.textContent="";done()})
  .catch(function(){btn.disabled=false;hint.textContent=T.fail})});
document.querySelectorAll("[data-to]").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();
 if(a.dataset.to==="top"){scrollTo({top:0,behavior:"smooth"});return}
 box.scrollIntoView({behavior:"smooth",block:"start"});
 setTimeout(function(){var x=box.dataset.step==="2"?f.querySelector(".pf-pill"):f.querySelector(".pf-tile");x&&x.focus({preventScroll:true})},750)})});
/* the floating button shows once the opt-in box is scrolled past, and goes away for good at the how-it-works button (never over the FAQ or the end) */
var fl=document.querySelector(".pp-float"),stop=document.querySelector(".pp-how .pf-go");
function flt(){if(!fl)return;var b=box.getBoundingClientRect(),t=stop?stop.getBoundingClientRect().top:1e9;fl.classList.toggle("on",b.bottom<0&&t>innerHeight)}
addEventListener("scroll",flt,{passive:true});addEventListener("resize",flt);flt();
/* each benefit's red scene plays when it scrolls into view, and replays while you stay on it */
var rm=matchMedia("(prefers-reduced-motion: reduce)").matches;
document.querySelectorAll(".pr-st").forEach(function(st){var sc=st.querySelector(".pp-sc"),q=[],tm,vis=0;
 function fit(){var w=sc.clientWidth,nw=w<540;st.classList.toggle("nw",nw);
  var cw=nw?400:600,ch=nw?340:300,k=Math.min(1.15,w/cw);st.style.setProperty("--k",k);st.style.setProperty("--ch",ch*k+"px");st.style.setProperty("--x",Math.max(0,(w-cw*k)/2)+"px")}
 fit();if(window.ResizeObserver)new ResizeObserver(fit).observe(st);else addEventListener("resize",fit);
 function seq(){sc.querySelectorAll("[data-seq]").forEach(function(e){var v=e.dataset.seq.split("|"),a=e.dataset.at.split("|");
  if(rm){e.textContent=v[v.length-1];return}e.textContent=e.dataset.z||"";
  v.forEach(function(x,n){q.push(setTimeout(function(){e.textContent=x;e.classList.remove("pop");void e.offsetWidth;e.classList.add("pop")},+a[n]))})})}
 function play(){clearTimeout(tm);q.forEach(clearTimeout);q=[];sc.classList.remove("on");void st.offsetWidth;sc.classList.add("on");seq();
  tm=setTimeout(function(){if(vis)play()},(+sc.dataset.dur||7000)+1600)}
 if(rm||!window.IntersectionObserver){sc.classList.add("on");seq();return}
 new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){if(!vis){vis=1;play()}}else vis=0})},{threshold:.4}).observe(st)});
var PC=document.querySelector(".pc-tilt"),CA=document.querySelector(".pp-card");
if(PC&&!rm&&matchMedia("(hover: hover)").matches){CA.addEventListener("mousemove",function(e){var r=CA.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;
 PC.style.setProperty("--ry",(-18+x*26)+"deg");PC.style.setProperty("--rx",(12-y*18)+"deg")});
 CA.addEventListener("mouseleave",function(){PC.style.removeProperty("--ry");PC.style.removeProperty("--rx")})}
})();</script>"""

PAGE_PTS = [
    ["Your photos, prices and booking link on every guide in your niche",
     "Placed right where travelers are deciding who to book",
     "In English and Spanish, for travelers from everywhere",
     "Live as soon as we're set up, with no work on your side"],
    ["Travelers message you directly on WhatsApp, or book on your site",
     "They talk to you, not to a booking site",
     "We follow up with travelers who haven't booked yet",
     "You keep your prices and your way of working"],
    ["After each booking, we ask your guests for a Google review",
     "More reviews mean more travelers trust you and pick you",
     "Nothing for you to chase or remember"],
    ["We publish new guides in your niche every month",
     "Your listing goes on each new guide",
     "Older guides keep gaining readers as they rank on Google"],
    ["How many travelers read the guides in your sector",
     "How many of them could message you",
     "How many bookings that could mean each month",
     "Free, in your inbox in minutes, with no commitment"],
]

TYPE_IC = {
    "hotel": '<path d="M3 19V6M21 19v-6a3 3 0 0 0-3-3h-8v6M3 16h18"/><circle cx="6.5" cy="12" r="2"/>',
    "tours": '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2.2 4.8-4.8 2.2 2.2-4.8z"/>',
    "boat": '<path d="M3 16h18l-2.5 4h-13z"/><path d="M12 3v13M12 4.5l6 8.5h-6"/>',
    "fish": '<path d="M3.5 12c3-4.2 7.2-5.4 11-4.5 2.3.6 4.3 2.3 5.5 4.5-1.2 2.2-3.2 3.9-5.5 4.5-3.8.9-8-.3-11-4.5z"/><path d="M3.5 12 2 8.5M3.5 12 2 15.5"/><circle cx="15.5" cy="11" r=".9" fill="currentColor"/>',
    "trans": '<path d="M21 4 3 11l7 2.5L12.5 21z"/><path d="m10 13.5 4.5-4.5"/>',
    "re": '<path d="M4 11 12 4l8 7v9H4z"/><path d="M10 20v-5h4v5"/>',
    "other": '<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>',
}
CHV = '<svg class="chv" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
HERO_BAND = "condo-towers-along-the-cinta-costera-f196957f-hero-1920.webp"   # the skyline seen from the Cinta Costera (owner's pick, 2026-12-03)
BAND_OPTS = [("A", HERO_BAND, "50% 57%", "Cinta Costera at dusk"),
             ("B", "cinta-costera-de-panama-73b9b3f5-gallery.webp", "50% 42%", "Cinta Costera at night"),
             ("C", "panama-city-skyline-from-the-waterfront-17477516-hero-1920.webp", "50% 50%", "Panama City hub hero: the skyline across the bay")]
SHOW_HERO_GRAPHIC = False   # the photo stamps + WhatsApp messages + Booked stamp; set True to bring it back above the form
HERO_STAMPS = [("string-lights-hang-between-colonial-style-2564872-gallery.webp", -6),
               ("grupo-disfrutando-de-aguas-rapidas-emocionantes-36791113-hero-960-w480.webp", 2),
               ("a-green-roofed-boat-crosses-turquoise-30826587-wide.webp", 6)]
# Stat pills under the H1 (owner asked for real numbers, 2026-12-03; this reverses the old "no traffic numbers" rule).
# Sources: Search Console export "NOV 25 REPORT/panamaspot-2/Chart.csv" = 112,523 impressions in the 28 days to 2026-11-23
# (56,821 the 28 days before); GA4 property 552125896, Nov 2026 without Paid Search = 3,828 users (Oct 2,173 -> +76%).
# Refresh these before launch and every month.
H1_OPTS = ["Be the first business travelers find in Panama"]   # chosen 2026-12-03
def h1_html(t):
    head, last = t.rsplit(" ", 1)
    return f'{head} <span class="nw">{last}<i class="dt"></i></span>'
STATS = [("112K+", "monthly impressions"), ("+76%", "growth last month"), ("3,800+", "monthly visitors")]
HERO_PTS = ["On every guide in your sector, in English and Spanish",
            "Travelers message you directly, and we follow up until they book",
            "See your numbers before you pay anything"]
STEPS = [("Tell us about your business", "Pick what you run and where your customers go. It's one short form."),
         ("Get your numbers by email", "In minutes: how many travelers read the guides in your sector, and how many bookings that could mean for you."),
         ("Start getting bookings", "If the numbers make sense, we set up a call and put your business on the guides.")]

SITE = "https://panamaspot.com"

def live_head(head, lang, t):
    """The contact page's head with its URLs, titles, description and share image swapped for the partner page's."""
    url = SITE + PARTNERS_URL[lang]
    for old in ("/contact", "/es/contacto"):
        head = head.replace(f'"{SITE}{old}"', f'"{SITE}{PARTNERS_URL["es" if old.startswith("/es") else "en"]}"')
    head = re.sub(r"<title>.*?</title>", f"<title>{t['title']}</title>", head, count=1, flags=re.S)
    esc = lambda x: x.replace('"', "&quot;")
    for attr, key in (('name="description"', "desc"), ('property="og:description"', "desc"), ('name="twitter:description"', "desc"),
                      ('property="og:title"', "title"), ('name="twitter:title"', "title"), ('property="og:image:alt"', "share_alt")):
        head, k = re.subn(r'<meta ' + attr + r' content="[^"]*"/>', f'<meta {attr} content="{esc(t[key])}"/>', head)
        assert k == 1, (lang, attr, k)
    head, k = re.subn(r'https://panamaspot\.com/images/social/contact[a-z-]*-share\.jpg', f"{SITE}/images/social/partners-share.jpg", head)
    assert k == 2, ("share image", k)
    assert f'<link href="{url}" rel="canonical"/>' in head and 'content="index, follow"' in head, lang
    return head

def partners_page(lang="en"):
    t = L[lang]
    src = {"en": "contact.html", "es": "es/contacto.html"}[lang]
    h = (P / src).read_text()
    head = h.split("</head>", 1)[0] + "</head>\n"
    body_tag = re.search(r"</head>\s*(<body[^>]*>)", h).group(1)
    logo = re.search(r'<a class="logo" href="/[^"]*">.*?</a>', h, flags=re.S).group(0)
    tiles = "".join(f'<button type="button" class="pf-tile" aria-pressed="false" data-v="{k}" data-l="{v.replace("&", "&amp;")}">{ic(TYPE_IC[k], 1.7)}<span>{v}</span>{CHV}</button>' for k, v in t["types"])
    pills = "".join(f'<button type="button" class="pf-pill" aria-pressed="false" data-v="{k}">{v}</button>' for k, v in t["areas"])
    stats = "".join(f"<li><b>{n}</b>{v}</li>" for n, v in t["stats"])
    more = f' <a class="pp-more" href="#get-numbers" data-to="form">{t["more"]}</a>'
    pts = "".join(f'<li><span class="ic">{ic(pth)}</span><div><b>{bt}</b><span>{bd}{more if k == len(PAGE_BEN) - 1 else ""}</span></div></li>'
                  for k, ((pth, _, _), (bt, bd)) in enumerate(zip(PAGE_BEN, t["ben"])))
    trust = "".join(f"<li>{ic(p)}{v}</li>" for (p, _), v in zip(TRUST3, t["trust"]))
    foot = "".join(f'<a href="{u}">{v}</a>' for u, v in t["foot_links"])
    hv_html = ""   # the hero graphic (SHOW_HERO_GRAPHIC) is retired on the short page
    form_js = FORM_JS.replace("<script>(function(){", "<script>(function(){var T=" + json.dumps(t["js"], ensure_ascii=False) + ";", 1)
    body = f"""{body_tag}
<main class="pp">
<section class="pp-hero" id="top">
<div class="pp-band"><img src="/images/v2/{HERO_BAND}" alt="{t['band_alt']}" fetchpriority="high" decoding="async"/><div class="pp-in pp-nav">{logo}</div></div>
<div class="pp-in">
  <div class="pp-top">
    <div class="pp-copy">
      <h1 id="pp-h1">{h1_html(t['h1'])}</h1>
      <ul class="pp-stats">{stats}</ul>
      <p class="pp-sub">{t['sub']}</p>
    </div>
    <div class="pp-side">
    {hv_html}
    <div class="pf" id="get-numbers" data-step="1">
      <form id="pf" name="partner-numbers" method="POST" data-netlify="true" netlify-honeypot="bot-field" novalidate>
        <input type="hidden" name="form-name" value="partner-numbers"><input type="hidden" name="business_type" id="h-type"><input type="hidden" name="destinations" id="h-areas"><input type="hidden" name="page" id="h-page">
        <p class="pf-bot" hidden><label>{t['bot']} <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
        <h2>{t['form_h2']}</h2>
        <div class="pf-prog"><span class="s1t">{t['step1']}</span><span class="s2t">{t['step2']}</span><i></i></div>
        <fieldset class="st1"><legend>{t['legend1']}</legend><div class="pf-tiles">{tiles}</div></fieldset>
        <div class="st2">
          <div class="pf-chosen"><span id="pf-picked"></span><button type="button" id="pf-back">{t['change']}</button></div>
          <div class="pf-other" id="o-type" hidden><label class="pf-f" for="type-other"><span>{t['other_l']}</span><input type="text" id="type-other" name="business_type_other" placeholder="{t['other_ph']}"></label></div>
          <fieldset><legend>{t['legend2']} <small>{t['legend2_s']}</small></legend><div class="pf-pills">{pills}</div></fieldset>
          <div class="pf-fields">
            <label class="pf-f" for="f-name"><span>{t['name_l']}</span><input type="text" id="f-name" name="name" autocomplete="name" placeholder="{t['name_ph']}"></label>
            <label class="pf-f" for="f-biz"><span>{t['biz_l']}</span><input type="text" id="f-biz" name="business" autocomplete="organization" placeholder="{t['biz_ph']}"></label>
            <label class="pf-f w" for="f-email"><span>{t['email_l']}</span><input type="email" id="f-email" name="email" autocomplete="email" inputmode="email" placeholder="{t['email_ph']}"></label>
          </div>
          <button type="submit" class="pf-sub">{t['cta']} {ARROW}</button>
          <span class="pf-hint" id="hint" role="status"></span>
        </div>
        <ul class="pf-tr">{trust}</ul>
      </form>
      <div class="pf-done" id="pf-done" hidden><h2>{t['done_h2']}</h2>
        <p>{t['done_p']}</p></div>
    </div>
    </div>
    <ul class="pp-pts">{pts}</ul>
  </div>
</div></section>
<div class="pp-in pp-foot"><span>{t['foot']}</span><span>{foot}</span></div>
</main>
{form_js}
</body></html>
"""
    # Self-hosted, preloaded body font (same swap scripts/build-static.mjs makes at deploy): with the
    # Google Fonts link the page first painted in Helvetica and jumped a second or two later.
    gh = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600;700&display=swap">'
    assert gh in head
    head = head.replace(gh, LOCAL_HANKEN)
    # The source page's hero preload (a photo this page never shows) competed with the page's own files.
    head, k = re.subn(r'<link rel="preload" as="image"[^>]*>\n?', '', head); assert k == 1
    # Page CSS goes in <head>, last, so the first paint is already styled (it used to sit after </main>).
    head = live_head(head, lang, t).replace("</head>", PP_CSS + "\n</head>", 1)
    # The guide boxes' stylesheets: nothing on this page uses them, and each one held up the first paint.
    head, k1 = re.subn(r'<!--evx:css-->.*?<!--/evx:css-->', '', head, flags=re.S)
    head, k2 = re.subn(r'<link rel="stylesheet" href="/css/partner-cta.css">', '', head)
    assert "evalley-cta.css" not in head and "partner-cta.css" not in head, (k1, k2)
    ld = {"@context": "https://schema.org", "@type": "WebPage", "@id": f"{SITE}{PARTNERS_URL[lang]}#webpage", "url": SITE + PARTNERS_URL[lang],
          "name": t["title"], "description": t["desc"], "inLanguage": lang,
          "isPartOf": {"@id": f"{SITE}/#website"}, "publisher": {"@id": f"{SITE}/#organization"}}
    body = body.replace("</main>", '</main>\n<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>", 1)
    out = P / {"en": "partners.html", "es": "es/partners.html"}[lang]
    out.parent.mkdir(exist_ok=True)
    out.write_text(head + body)

def write_snippets():
    """The four generic blocks as standalone files, ready to swap into the <!--evx:*--> slots at launch."""
    d = ROOT / "design/partner-cta/blocks"
    d.mkdir(parents=True, exist_ok=True)
    for name, html in zip(("banner", "offer", "rail", "closer"), blocks(GENERIC)):
        (d / f"{name}.html").write_text(html)

if __name__ == "__main__":
    (P / "css/partner-cta.css").write_text(CSS)
    casco_page(); caldera_page(); partners_page(); write_snippets(); photo_options_page()
    partners_page("es"); es_caldera_page()
    print("wrote", *sorted(p.name for p in OUT.glob("*.html")))
