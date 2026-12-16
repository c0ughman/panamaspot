"""Sponsor mock-up, round 4: the four partner slots on the coffee guides, in Altieri's brand.

History (2026-12-07):
  round 1  our ps-* boxes re-skinned; rejected ("use their branding, not ours").
  round 2  everything redesigned in their brand (.al-*).
  round 3  kept Panamá Spot's pill buttons + round corners + slot sizes; banner brown; offer as a dark card.
  round 4  copy has to SELL. Banner: two shades darker brown, near-black brown ridges, no price.
           Rail: back to our rail height (247px, like the ps-/E-Valley rail), sells the whole experience, no hours/price.
           Offer: the spec list is gone; four benefits, each synced with its photo in the story.
           Closer: the clarity + risk-reversal slot: what it is, the price, what's included, why booking is safe; taller.
  Risk reversal uses only what is true on their site: you book direct with the farm, pick from open times on
  their calendar and pay on their own site. Their terms page is Odoo's placeholder and there is NO published
  cancellation/refund policy, so free cancellation etc. must not be claimed until Altieri confirms it.

Brand, from altiericoffee.com and their bags: Noto Sans JP headings + Outfit body, ink #171717,
brown #825A24, an ochre arch and fine-line mountain ridges (their bags), their drop logo.
Facts only from altiericoffee.com: /geney-boy-deluxe, /experiencias, /appointment/1.
Photos are Altieri's own (from their site), copied to public/images/partners/altieri/.
logo-white.png / logo-dark.png are transparent cut-outs of their logo, made from logo.webp.

Used on the Boquete guides (free month from 2026-12-16): scripts/partner_cta_rollout.py calls rollout_blocks().
Run this file only to rewrite public/css/altieri-cta.css after a CSS change.
The demo sent to Altieri (/preview/altieri-sponsor and its booking page) is a frozen copy; nothing rebuilds it.
"""
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "public"
OUT = P / "preview"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from altieri_book import RATING, REVIEWS, RV, STAR  # noqa: E402  same real Google reviews as the booking page

# Every CTA opens our booking funnel (design/partner-cta/altieri_book.py), which hands off to Altieri's Odoo booking page.
BOOK = {"en": "/book/altieri", "es": "/es/reservar/altieri"}
IMG = "/images/partners/altieri"
REL = 'rel="sponsored"'
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;600;700&family=Outfit:wght@300;400;500;600&display=swap">')
ARROW = '<i><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></i>'
CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 6 9 17l-5-5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def ic(paths):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'


I_FARM = ic('<path d="M3 20c3-5 6-8 9-8s6 3 9 8"/><path d="M12 12V5"/><path d="M12 8c-2-2-4-2-5-1 1 2 3 2 5 1Z"/>')
I_CAL = ic('<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="M8.5 14.5l2 2 4-4"/>')
I_LOCK = ic('<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>')


def ridges(w=600, h=160, seed=3, peaks=((120, 52), (300, 8), (470, 40), (590, 78)), rings=5, solid=True):
    """Fine-line mountains in the manner of their bags: nested outlines per peak."""
    rnd = random.Random(seed)
    out, n = [], 0
    for cx, top in sorted(peaks, key=lambda p: p[1]):
        hw = (h - top) * 1.55
        for k in range(rings):
            t = k / rings
            tk = top + (h - top) * t * 0.82
            hwk = hw * (1 - t * 0.55)
            pts = [(cx - hwk, h)]
            for f in (0.3, 0.55, 0.8):
                pts.append((cx - hwk * (1 - f), h - (h - tk) * f * (1 + rnd.uniform(-.12, .12))))
            pts.append((cx + rnd.uniform(-6, 6), tk))
            for f in (0.8, 0.55, 0.3):
                pts.append((cx + hwk * (1 - f), h - (h - tk) * f * (1 + rnd.uniform(-.12, .12))))
            pts.append((cx + hwk, h))
            d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            fill = ' fill="var(--al-bg,#fff)"' if (solid and k == 0) else ' fill="none"'
            out.append(f'<path d="{d}"{fill} pathLength="1" style="--d:{n * 0.07:.2f}s"/>')
            n += 1
    return f'<svg class="al-ridge" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{"".join(out)}</svg>'


def al_stars(fill=5.0):
    full, part = int(fill), round((fill - int(fill)) * 100)
    out = "".join(f'<i class="on">{STAR}</i>' for _ in range(full))
    if part:
        out += f'<i class="pt" style="--p:{part}%">{STAR}{STAR}</i>'
    out += "".join(f"<i>{STAR}</i>" for _ in range(5 - full - (1 if part else 0)))
    return f'<span class="al-s5">{out}</span>'


def al_rating(t, cls=""):
    """Google rating pill (no logo): stars, 4.6, review count."""
    return (f'<span class="al-rt {cls}">{al_stars(float(RATING["score"]))}<b>{RATING["score"]}</b>'
            f'<span>· {t["rt"].format(n=RATING["count"])}</span></span>')


def al_reviews(t, lang):
    """The booking page's review slider, bigger, for the closer. ES shows only reviews written in Spanish."""
    cards = []
    for r in REVIEWS:
        if lang == "es" and "es" not in r:
            continue
        text = re.sub(r"(Geney Boy Deluxe)", r"<strong>\1</strong>", r["es"] if lang == "es" else r["en"], flags=re.I)
        body = "".join(f"<p>{x}</p>" for x in text.split("\n") if x.strip())
        meta = r["meta"].replace(" reviews", " reseñas") if lang == "es" else r["meta"]
        tr = f'<small class="al-tr">{t["rv_tr"]}</small>' if lang == "en" and "es" in r else ""
        ph = "".join(f'<img src="{RV}/{r["av"]}-{i + 1}.webp" alt="" loading="lazy" decoding="async"/>' for i in range(r["photos"]))
        cards.append(f'<article class="al-rc"><header><img class="al-av" src="{RV}/{r["av"]}.webp" alt="" loading="lazy"/>'
                     f'<span><b>{r["name"]}</b><small>{meta}</small></span></header>'
                     f'<div class="al-rm">{al_stars(5)}<small>{r["date"][1 if lang == "es" else 0]} · Google</small></div>'
                     f'<div class="al-rx">{body}</div>{tr}'
                     + (f'<div class="al-rp">{ph}</div>' if ph else "") + '</article>')
    track = "".join(cards)
    return (f'<div class="al-rvw" aria-label="{t["rv_label"]}"><div class="al-rvt" style="--n:{len(cards)}">{track}'
            f'<div class="al-rvd" aria-hidden="true">{track}</div></div></div>')


L = {
    # Every claim below is checked against altiericoffee.com (2026-12-07):
    #   T = /geney-boy-deluxe   "2:30 hrs · $70 pp"; "Learn about our traceability from seed to the final cup, with a panoramic walk,
    #       a tour of the processing area, a guided tasting, and to conclude, a toast at the Coffee Shop."
    #   B = /appointment/1 (Geney Boy Deluxe): "2:30 Hrs", "Price P/P $70.00"; Utility vehicle tour through the coffee plantations;
    #       Panoramic tour exploring the history of coffee in Panama; Learn about the agronomic culture and the history of Altieri
    #       Specialty Coffee; Visit to the dry mill (Beneficio): processes, quality, and traceability; Guided tasting of three
    #       pour-over coffees, including the Geisha, where you will understand the attributes to evaluate in specialty coffee.
    #       Flow: Meeting > Date & time > Details > Payment > Booked; "Select a date & time". Meeting: Calle Arco Iris, Alto Lino, Boquete.
    #   E = /experiencias: "Guided panoramic tour of our plantation and Operations Center" ... "2 Hrs - $70p/p" (conflicts with 2:30).
    # 2026-12-07 the user approved these wordings although the site doesn't use them: "Altieri Coffee Farm" / "Finca Altieri",
    # "all-inclusive", "Everything included", the dry mill "at work", "each lot", "how coffee came to Panama", "Book direct with the farm",
    # "Taste Geisha where it's grown" (Boquete is where it's grown), "for $70" (per person is implied).
    # Still never claimed: cancellation/refunds or anything else not on their site.
    "en": dict(
        aria="Partner: Altieri Specialty Coffee",
        rt="{n} reviews", rv_label="Google reviews of Altieri Specialty Coffee", rv_tr="Translated from Spanish",
        sp="Partner of Panamá Spot",
        partner="Partner",
        b_h="Taste Geisha where it’s grown.",
        b_p="<strong>Take Altieri Coffee Farm’s all-inclusive coffee tour:</strong> ride through the plantation, see the dry mill at work, then taste three coffees with a guide, Geisha included.",
        go="Check dates and book",
        o_h="What you’ll do at Altieri Coffee Farm.",
        o_ben=[("plantation.webp", "You ride through the plantation.", "By utility vehicle, hearing how coffee came to Panama."),
               ("mill-cherries.webp", "You see the dry mill at work.", "How each lot is processed and traced."),
               ("cupping-table.webp", "You taste three coffees, Geisha included.", "A guided pour-over tasting: learn what’s evaluated in specialty coffee."),
               ("coffee-shop.webp", "You finish with a toast.", "At the Coffee Shop, to conclude the visit.")],
        o_note="Book direct with the farm on altiericoffee.com",
        r_h="Altieri Coffee Farm’s all-inclusive tour.",
        r_sub="Plantation, dry mill and a Geisha tasting.",
        c_h="The full coffee farm experience, for $70.",
        c_meta=["Geney Boy Deluxe", "2:30 hrs", "$70 per person", "Alto Lino, Boquete"],
        c_inc="Everything included",
        c_li=[("Plantation tour", "by utility vehicle"), ("Panoramic walk", "through the history of coffee"),
              ("Altieri’s history", "and agronomic culture"), ("Dry mill visit:", "processes, quality, traceability"),
              ("Guided tasting", "of 3 pour-over coffees"), ("Geisha", "included in the tasting"),
              ("Specialty attributes:", "what’s evaluated in a cup"), ("A toast", "at the Coffee Shop")],
        c_btn="Check dates and book",
        c_safe=[(I_FARM, "Book direct with the farm"), (I_CAL, "Pick your date and time online"), (I_LOCK, "Pay on Altieri’s site")],
    ),
    "es": dict(
        aria="Socio: Altieri Specialty Coffee",
        rt="{n} reseñas", rv_label="Reseñas de Google de Altieri Specialty Coffee", rv_tr="",
        sp="Panamá Spot Partner",
        partner="Partner",
        b_h="Prueba el Geisha donde se cultiva.",
        b_p="<strong>Haz el tour de café todo incluido de la Finca Altieri:</strong> recorre la plantación, mira el beneficio seco en acción y cata tres cafés con un guía, Geisha incluido.",
        go="Ver fechas y reservar",
        o_h="Lo que vas a hacer en la Finca Altieri.",
        o_ben=[("plantation.webp", "Recorres la plantación.", "En vehículo utilitario, mientras descubres cómo llegó el café a Panamá."),
               ("mill-cherries.webp", "Ves el beneficio seco en acción.", "Cómo se procesa y se rastrea cada lote."),
               ("cupping-table.webp", "Catas tres cafés, Geisha incluido.", "Una cata guiada de filtrados: aprendes qué se evalúa en un café de especialidad."),
               ("coffee-shop.webp", "Cierras con un brindis.", "En la cafetería, para concluir la visita.")],
        o_note="Reservas directo con la finca en altiericoffee.com",
        r_h="Tour Finca Altieri: todo&nbsp;incluido.",
        r_sub="Plantación, beneficio y cata de Geisha.",
        c_h="La experiencia completa en la finca, por $70.",
        c_meta=["Geney Boy Deluxe", "2:30 h", "$70 por persona", "Alto Lino, Boquete"],
        c_inc="Todo incluido",
        c_li=[("Recorrido por la plantación", "en vehículo utilitario"), ("Paseo panorámico", "por la historia del café"),
              ("La historia de Altieri", "y su cultura agronómica"), ("Visita al beneficio seco:", "procesos, calidad, trazabilidad"),
              ("Cata guiada", "de 3 cafés filtrados"), ("Geisha", "incluido en la cata"),
              ("Atributos del café:", "qué se evalúa en una taza"), ("Un brindis", "en la cafetería")],
        c_btn="Ver fechas y reservar",
        c_safe=[(I_FARM, "Reservas directo con la finca"), (I_CAL, "Eliges fecha y hora en línea"), (I_LOCK, "Pagas en la web de Altieri")],
    ),
}

CSS = """<style id="altieri-sponsor">
.al{--al-ink:#171717;--al-brown:#825A24;--al-brown-d:#6a4819;--al-ochre:#9C6C1D;--al-gold:#dcb36a;--al-line:#a58676;--al-bg:#fff;
  font-family:Outfit,system-ui,sans-serif;color:var(--al-ink);-webkit-font-smoothing:antialiased}
.al a{text-decoration:none}
.al p,.al h3,.al ul,.al ol,.al figure{margin:0;padding:0}
.al-h{font-family:"Noto Sans JP",sans-serif;font-weight:700;letter-spacing:-.01em}
.al-sp{font:400 12px/1.3 Outfit,sans-serif}
.al-logo{display:block;height:auto}
/* buttons: Panamá Spot's pill with the arrow circle, in Altieri's brown (white on dark surfaces) */
.al-btn{display:inline-flex;align-items:center;gap:12px;background:var(--al-brown);color:#fff !important;font:700 15.5px/1 var(--sans);padding:8px 8px 8px 22px;border-radius:999px;white-space:nowrap;transition:background .15s;box-shadow:0 10px 24px -12px rgba(90,58,18,.8)}
.al-btn i{width:34px;height:34px;border-radius:50%;background:rgba(255,255,255,.2);display:grid;place-items:center;transition:transform .2s}
.al-btn i svg{width:17px;height:17px}
.al-btn:hover{background:var(--al-brown-d)}
.al-btn:hover i{transform:translateX(3px)}
.al-btn.w{background:#fff;color:var(--al-brown) !important;box-shadow:0 10px 24px -12px rgba(0,0,0,.55)}
.al-btn.w i{background:rgba(130,90,36,.13)}
.al-btn.w:hover{background:#f7f0e5}
.al-ridge{display:block;width:100%;height:100%;pointer-events:none}
.al-ridge path{stroke:var(--al-line);stroke-width:1;vector-effect:non-scaling-stroke;stroke-dasharray:1;stroke-dashoffset:1;transition:stroke-dashoffset 2.4s cubic-bezier(.45,0,.2,1) var(--d)}
.al.in .al-ridge path{stroke-dashoffset:0}

/* 1 banner: deep brown, near-black brown ridges; our banner's footprint */
.al-banner{position:relative;display:grid;grid-template-columns:200px minmax(0,1fr);gap:22px 46px;align-items:center;margin-top:30px;padding:32px 36px 32px 32px;border-radius:24px;overflow:hidden;
  background:radial-gradient(90% 120% at 100% 0%,#674519 0%,rgba(103,69,25,0) 60%),linear-gradient(160deg,#573a13 0%,#432c0d 100%);color:#fff}
.al-banner .al-rg{position:absolute;right:-30px;bottom:-2px;width:66%;height:82%}
.al-banner .al-ridge path{stroke:#2a1b07;stroke-width:1.3}
.al-banner .al-ph{position:relative;z-index:1;display:block;aspect-ratio:4/5;grid-row:1/3}
.al-banner .al-phi{position:absolute;inset:0;border-radius:16px;overflow:hidden;box-shadow:0 18px 30px -16px rgba(0,0,0,.75)}
.al-banner .al-phi img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scale(1.12);transition:transform 2.2s cubic-bezier(.2,.7,.2,1)}
.al-badge{position:absolute;z-index:2;top:-14px;right:-18px;width:70px;height:70px;border-radius:50%;background:#fff;display:grid;place-items:center;box-shadow:0 10px 22px -8px rgba(0,0,0,.6),0 0 0 3px rgba(255,255,255,.25)}
.al-badge img{width:50px;height:auto;display:block}
.al-banner.in .al-phi img{transform:scale(1)}
.al-banner .al-bd{position:relative;z-index:1;display:grid;gap:9px;align-content:center}
.al-banner .al-logo{width:74px;margin-bottom:4px}
.al-banner .al-h{font-size:clamp(28px,2.6vw,34px);line-height:1.1;color:#fff;text-wrap:balance}
.al-banner .al-p{font-size:16px;line-height:1.5;color:rgba(255,255,255,.86);max-width:50ch}
.al-banner .al-p strong{color:#fff;font-weight:700}
.al-banner .al-bd{align-self:end;padding-top:14px}
/* button + rating in one row under the text (2026-12-15: the old third column squeezed the text) */
@media (min-width:601px){.al-banner .al-go{grid-column:2;align-self:start;display:flex;flex-wrap:wrap;align-items:center;justify-content:flex-start;gap:12px 18px}}
.al-banner .al-m{font:600 13.5px/1.3 var(--sans);color:var(--al-gold)}
.al-banner .al-btn{position:relative;z-index:1}
.al-banner .al-sp{position:absolute;z-index:1;right:22px;top:16px;color:rgba(255,255,255,.55)}
@media (max-width:760px){.al-banner{grid-template-columns:160px minmax(0,1fr);gap:18px 36px;padding:28px 26px}}

/* 2 offer: a dark card; four benefits, each lit in turn with its photo */
.al-offer{position:relative;margin-top:30px;border-radius:26px;overflow:hidden;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.86fr);background:#25190d;color:#fff}
.al-ol{padding:clamp(26px,3.2vw,36px);display:grid;gap:18px;align-content:center}
.al-ol .al-logo{width:70px}
.al-ol .al-h{font-size:clamp(26px,2.6vw,33px);line-height:1.12;color:#fff}
.al .al-steps{list-style:none;display:grid;gap:18px}
.al-steps li{display:grid;grid-template-columns:34px minmax(0,1fr);gap:14px;align-items:start}
.al-steps .al-n{width:34px;height:34px;border-radius:50%;display:grid;place-items:center;font:700 15px/1 var(--sans);color:rgba(255,255,255,.6);background:rgba(255,255,255,.08);box-shadow:inset 0 0 0 1px rgba(255,255,255,.2);transition:background .4s,color .4s,box-shadow .4s,transform .4s}
.al-steps li.on .al-n{background:var(--al-gold);color:#2a1b07;box-shadow:0 0 0 5px rgba(220,179,106,.18);transform:scale(1.06)}
.al-steps b{display:block;font:600 17px/1.35 "Noto Sans JP",sans-serif;color:#fff;padding-top:5px}
.al-steps span.al-s{display:block;font:400 15px/1.45 Outfit,sans-serif;color:rgba(255,255,255,.66);margin-top:2px;text-wrap:pretty}
.al-cta{display:grid;gap:10px;justify-items:start}
.al-cta small{font:400 13px/1.3 Outfit,sans-serif;color:rgba(255,255,255,.55)}
.al-st{position:relative;min-height:566px;overflow:hidden;background:#1a1109}
.al-st > img:not(.al-logo){position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transform:scale(1.08);transition:opacity .9s ease,transform 5s linear}
.al-st > img.on{opacity:1;transform:scale(1)}
.al-st::after{content:"";position:absolute;inset:0;background:linear-gradient(rgba(0,0,0,.4),rgba(0,0,0,0) 24%,rgba(0,0,0,0) 70%,rgba(0,0,0,.55));pointer-events:none}
.al-st .al-logo{position:absolute;z-index:2;left:22px;bottom:20px;width:82px}
.al-bars{position:absolute;z-index:2;left:18px;right:18px;top:18px;display:grid;grid-template-columns:repeat(4,1fr);gap:6px}
.al-bars span{display:block;height:3px;border-radius:3px;background:rgba(255,255,255,.35);overflow:hidden}
.al-bars b{display:block;height:100%;width:0;background:#fff}
.al-offer .al-sp{position:absolute;z-index:2;right:22px;top:36px;color:rgba(255,255,255,.75)}
@media (max-width:760px){.al-offer{grid-template-columns:1fr}.al-st{min-height:380px;order:-1}}

/* 3 rail: same height as our rail card (247px); the art panel is a slice of their bag */
.al-rail{display:grid;gap:4px;padding:8px;border-radius:18px;background:#f4f0ea}
.al-bag{position:relative;display:block;aspect-ratio:5/1.6;border-radius:12px;overflow:hidden;background:#fff;--al-bg:#fff}
.al-bag .al-bgi{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 55%}
.al-bag::after{content:"";position:absolute;inset:0;background:linear-gradient(rgba(0,0,0,0) 55%,rgba(0,0,0,.25))}
.al-arch{z-index:1}
.al-arch{position:absolute;left:50%;bottom:0;width:140px;height:26px;border-radius:70px 70px 0 0;background:var(--al-ochre);color:#fff;display:grid;place-items:center;padding-top:6px;
  font:500 9.5px/1 Outfit,sans-serif;letter-spacing:.2em;transform:translate(-50%,100%);transition:transform .9s cubic-bezier(.2,.8,.2,1) .6s}
.al.in .al-arch{transform:translate(-50%,0)}
.al-bag .al-pt{position:absolute;z-index:1;right:8px;top:8px;font:600 10.5px/1 var(--sans);color:#55575c;background:#fff;padding:5px 8px;border-radius:999px;box-shadow:0 2px 6px rgba(0,0,0,.2)}
.al-rail .al-bd{display:grid;gap:8px;padding:10px 10px 8px}
.al-rail .al-h{font-size:21px;line-height:1.18;color:var(--al-ink)}
.al-rail .al-sub{font:400 13.5px/1.45 Outfit,sans-serif;color:#62656c}
.al-rail .al-btn{justify-content:space-between;font-size:14px;padding:6px 6px 6px 16px;margin-top:2px}
.al-rail .al-btn i{width:28px;height:28px}

/* 4 closer: the clear one. What it is, the price, what's included, why booking is safe */
.al-closer{position:relative;display:grid;place-items:center;min-height:680px;border-radius:28px;overflow:hidden;background:#2a1d0e;color:#fff;text-align:center}
.al-sl{position:absolute;inset:0}
.al-sl img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transform:scale(1.1);transition:opacity 1.8s ease,transform 9s linear}
.al-sl img.on{opacity:1;transform:scale(1)}
.al-shade{position:absolute;inset:0;background:linear-gradient(to top,rgba(96,62,20,.98) 0%,rgba(104,68,22,.88) 34%,rgba(60,40,14,.62) 64%,rgba(10,8,5,.55) 100%)}
.al-ov{position:relative;display:grid;justify-items:center;gap:22px;max-width:880px;padding:60px 26px 54px}
.al-ov > *{opacity:0;transform:translateY(16px);transition:opacity .9s ease,transform .9s cubic-bezier(.2,.8,.2,1)}
.al-ov > :nth-child(2){transition-delay:.1s}.al-ov > :nth-child(3){transition-delay:.2s}.al-ov > :nth-child(4){transition-delay:.3s}.al-ov > :nth-child(5){transition-delay:.4s}.al-ov > :nth-child(6){transition-delay:.5s}
.al.in .al-ov > *{opacity:1;transform:none}
.al-closer .al-logo{width:108px}
.al-closer .al-h{color:#fff;font-size:clamp(34px,4.4vw,54px);line-height:1.06;max-width:18ch}
.al .al-meta{list-style:none;display:flex;flex-wrap:wrap;justify-content:center;gap:4px 0;margin-top:-6px}
.al-meta li{font:500 16px/1.2 Outfit,sans-serif;color:rgba(255,255,255,.92);padding:0 14px;border-left:1px solid rgba(255,255,255,.35)}
.al-meta li:first-child{border-left:0}
.al-meta li:first-child{font-weight:600;color:var(--al-gold)}
.al-incw{width:100%;max-width:820px;padding:18px 26px 22px;border-radius:20px;background:rgba(255,255,255,.08);box-shadow:inset 0 0 0 1px rgba(255,255,255,.16);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);box-sizing:border-box}
.al-incl{font:600 11.5px/1 Outfit,sans-serif;letter-spacing:.2em;text-transform:uppercase;color:var(--al-gold);margin-bottom:14px !important}
.al .al-inc{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:11px 30px;list-style:none;text-align:left}
.al-inc li{display:grid;grid-template-columns:22px minmax(0,1fr);gap:10px;align-items:start;font:400 15.5px/1.4 Outfit,sans-serif;color:rgba(255,255,255,.75)}
.al-inc li b{font-weight:600;color:#fff}
.al-inc li svg{width:22px;height:22px;padding:5px;margin-top:-1px;border-radius:50%;background:var(--al-gold);color:#3a2708;box-sizing:border-box}
.al-closer .al-btn{font-size:16.5px;padding:10px 10px 10px 26px}
.al-closer .al-btn i{width:38px;height:38px}
.al-safe{list-style:none;display:flex;flex-wrap:wrap;justify-content:center;gap:6px 22px;margin-top:-10px}
.al-safe li{display:inline-flex;align-items:center;gap:7px;font:500 13px/1 Outfit,sans-serif;color:#fff}  /* plain white icon + text, no pill */
.al-safe svg{width:15px;height:15px;color:#fff}
.al-closer .al-sp{position:absolute;right:24px;top:20px;color:rgba(255,255,255,.65)}
@media (max-width:640px){.al .al-inc{grid-template-columns:1fr}.al-incw{padding:16px 18px 18px}.al-closer .al-sp{right:50%;transform:translateX(50%);white-space:nowrap;top:14px}.al-ov{padding-top:46px}}

/* Google rating pill (no logo) + review slider: same reviews and star colour as the booking page */
.al{--al-star:#f8ca55}
.al-s5{display:inline-flex;gap:1px}
.al-s5 i{width:12px;height:12px;color:rgba(255,255,255,.28);position:relative;display:block}
.al-s5 i svg{width:100%;height:100%;fill:currentColor;display:block}
.al-s5 i.on{color:var(--al-star)}
.al-s5 i.pt svg+svg{position:absolute;inset:0;color:var(--al-star);clip-path:inset(0 calc(100% - var(--p)) 0 0)}
.al-rt{display:inline-flex;align-items:center;gap:6px;white-space:nowrap;font:500 13px/1 Outfit,sans-serif;color:rgba(255,255,255,.9)}
.al-rt b{font-weight:700;color:#fff}
.al-go{position:relative;z-index:1;display:grid;justify-items:center;gap:10px}
.al-rt.g{position:absolute;z-index:2;right:20px;bottom:20px;text-shadow:0 1px 8px rgba(0,0,0,.55)}
.al-rt.g .al-s5 i{filter:drop-shadow(0 1px 3px rgba(0,0,0,.45))}
.al-rvw{position:relative;align-self:end;width:100%;overflow:hidden;padding:0 0 34px;margin-top:-18px;-webkit-mask-image:linear-gradient(90deg,transparent,#000 5%,#000 95%,transparent);mask-image:linear-gradient(90deg,transparent,#000 5%,#000 95%,transparent);opacity:0;transition:opacity 1s ease .6s}
.al.in .al-rvw{opacity:1}
.al-rvt{display:flex;width:max-content;padding:6px 0 10px;animation:al-rv calc(var(--n) * 7s) linear infinite}
.al-rvt:hover{animation-play-state:paused}
.al-rvd{display:flex}
@keyframes al-rv{to{transform:translateX(-50%)}}
.al-rc{width:290px;flex:none;margin-right:14px;align-self:flex-start;background:#e9dfcc;color:var(--al-ink);text-align:left;border-radius:18px;padding:16px 16px 14px;cursor:pointer;box-shadow:0 10px 26px -12px rgba(20,12,4,.55)}
.al-rc header{display:flex;align-items:center;gap:10px}
.al-av{width:34px;height:34px;border-radius:50%;object-fit:cover;flex:none;background:#d8cab0}
.al-rc header span{min-width:0}
.al-rc header b{display:block;font:600 14.5px/1.2 Outfit,sans-serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.al-rc header small{display:block;font:400 12px/1.3 Outfit,sans-serif;color:#66594a;margin-top:1px}
.al-rm{display:flex;align-items:center;gap:7px;margin:10px 0 7px}
.al-rm .al-s5 i{width:13px;height:13px;color:#d2c2a4}
.al-rm .al-s5 i.on{color:var(--al-star)}
.al-rm small{font:400 12px/1 Outfit,sans-serif;color:#66594a}
.al-rx{font:400 14px/1.5 Outfit,sans-serif;color:#2e2a25;display:-webkit-box;-webkit-line-clamp:5;-webkit-box-orient:vertical;overflow:hidden}
.al-rx p{margin:0 0 5px !important}
.al-rx strong{font-weight:700}
.al-rc.open .al-rx{-webkit-line-clamp:unset;display:block}
.al-tr{display:block;font:italic 400 11px/1.3 Outfit,sans-serif;color:#7f725e;margin-top:3px}
.al-rp{display:flex;gap:6px;margin-top:10px}
.al-rp img{width:62px;height:62px;border-radius:10px;object-fit:cover}
.al-closer{grid-template-rows:1fr auto}
@media (max-width:760px){.al-go{justify-items:start;grid-column:1/-1}.al-rt.g{right:14px;bottom:16px}.al-rc{width:250px}}
/* phones (2026-12-09 round): banner centred, no "Partner of Panamá Spot" tag; closer runs edge to edge, square */
@media (max-width:600px){
  .al-banner{grid-template-columns:1fr;justify-items:center;text-align:center;gap:20px;padding:30px 22px 28px}
  .al-banner .al-ph{width:150px;grid-row:auto}
  .al-banner .al-bd{padding-top:0;justify-items:center}
  .al-banner .al-p{margin-inline:auto}
  .al-banner .al-go{grid-column:auto;justify-self:center;justify-items:center}
  .al-banner .al-sp{display:none}
  .al-banner .al-rg{width:100%;right:0}
  .al-closer{border-radius:0;margin-inline:calc(50% - 50vw)}
}
@media (prefers-reduced-motion:reduce){.al-rvt{animation:none}.al-rvw{overflow-x:auto}.al-rvd{display:none}}

@media (prefers-reduced-motion:reduce){.al *,.al *::before,.al *::after{transition:none !important}.al-sl img,.al-st > img{transform:none}}
</style>"""

JS = """<script>(function(){
var rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
function story(o){var im=o.querySelectorAll('.al-st > img:not(.al-logo)'),bars=o.querySelectorAll('.al-bars b'),ben=o.querySelectorAll('.al-steps li'),i=0,t,D=4500;
 function show(n){clearTimeout(t);im[i].classList.remove('on');i=n;im[i].classList.add('on');
  ben.forEach(function(b,k){b.classList.toggle('on',k===i)});
  bars.forEach(function(f,k){f.style.transition='none';f.style.width=k<i?'100%':'0';void f.offsetWidth;
   if(k===i){f.style.transition=rm?'none':'width '+D+'ms linear';f.style.width='100%'}});
  if(!rm)t=setTimeout(function(){show((i+1)%im.length)},D)}
 show(0)}
function slides(c){var im=c.querySelectorAll('.al-sl img'),i=0;if(rm||im.length<2)return;
 setInterval(function(){im[i].classList.remove('on');i=(i+1)%im.length;im[i].classList.add('on')},6000)}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;var el=e.target;el.classList.add('in');io.unobserve(el);
 if(el.classList.contains('al-offer'))story(el);if(el.classList.contains('al-closer'))slides(el)})},{threshold:.3});
document.querySelectorAll('.al').forEach(function(el){io.observe(el)});
document.querySelectorAll('.al-rc').forEach(function(c){c.onclick=function(){c.classList.toggle('open')}});
})();</script>"""


def blocks(lang):
    t = L[lang]
    BOOK_ = BOOK[lang]
    btn = lambda label, cls="al-btn": f'<a class="{cls}" href="{BOOK_}" {REL}>{label} {ARROW}</a>'
    white = f'<img class="al-logo" src="{IMG}/logo-white.png" alt="Altieri Specialty Coffee"/>'

    banner = f'''<!--psx:banner-->
<aside class="psx al al-banner" aria-label="{t["aria"]}">
  <div class="al-rg">{ridges(seed=7, solid=False)}</div>
  <a class="al-ph" href="{BOOK_}" {REL} tabindex="-1" aria-hidden="true"><span class="al-phi"><img src="{IMG}/cupping-table.webp" alt="" loading="lazy" decoding="async"/></span><span class="al-badge"><img src="{IMG}/logo-dark.png" alt=""/></span></a>
  <div class="al-bd">
    <h3 class="al-h">{t["b_h"]}</h3>
    <p class="al-p">{t["b_p"]}</p>
  </div>
  <div class="al-go">{btn(t["go"], "al-btn w")}{al_rating(t)}</div>
  <span class="al-sp">{t["sp"]}</span>
</aside><!--/psx-->
'''
    ben = "".join(f'<li{" class=\"on\"" if i == 0 else ""}><span class="al-n">{i + 1}</span><div><b>{h}</b><span class="al-s">{s}</span></div></li>'
                  for i, (_, h, s) in enumerate(t["o_ben"]))
    imgs = "".join(f'<img{" class=\"on\"" if i == 0 else ""} src="{IMG}/{f}" alt="" loading="lazy" decoding="async"/>' for i, (f, _, _) in enumerate(t["o_ben"]))
    bars = "<span><b></b></span>" * len(t["o_ben"])
    offer = f'''<!--psx:offer-->
<aside class="psx al al-offer" aria-label="{t["aria"]}">
  <div class="al-ol">
    <h3 class="al-h">{t["o_h"]}</h3>
    <ol class="al-steps">{ben}</ol>
    <div class="al-cta">{btn(t["go"])}<small>{t["o_note"]}</small></div>
  </div>
  <div class="al-st" aria-hidden="true">{imgs}<div class="al-bars">{bars}</div>{white.replace('alt="Altieri Specialty Coffee"', 'alt=""')}{al_rating(t, "g")}</div>
  <span class="al-sp">{t["sp"]}</span>
</aside><!--/psx-->
'''
    rail = f'''<!--psx:rail-->
<aside class="psx al al-rail" aria-label="{t["aria"]}">
  <a class="al-bag" href="{BOOK_}" {REL} tabindex="-1" aria-hidden="true">
    <img class="al-bgi" src="{IMG}/hand-cherries.webp" alt="" loading="lazy" decoding="async"/>
    <span class="al-arch">GENEY BOY DELUXE</span>
    <span class="al-pt">{t["partner"]}</span>
  </a>
  <div class="al-bd">
    <p class="al-h">{t["r_h"]}</p>
    <p class="al-sub">{t["r_sub"]}</p>
    {btn(t["go"])}
  </div>
</aside><!--/psx-->
'''
    inc = "".join(f"<li>{CHECK}<span><b>{k}</b> {v}</span></li>" for k, v in t["c_li"])
    meta = "".join(f"<li>{x}</li>" for x in t["c_meta"])
    safe = "".join(f"<li>{i}{x}</li>" for i, x in t["c_safe"])
    slides = "".join(f'<img{" class=\"on\"" if i == 0 else ""} src="{IMG}/{f}" alt="" loading="lazy" decoding="async"/>'
                     for i, f in enumerate(["cupping-table.webp", "hand-cherries.webp", "aerial.webp"]))
    closer = f'''<!--psx:closer-->
<section class="wrap band"><aside class="psx al al-closer" aria-label="{t["aria"]}">
  <div class="al-sl" aria-hidden="true">{slides}</div>
  <div class="al-shade"></div>
  <div class="al-ov">
    {white}
    <h3 class="al-h">{t["c_h"]}</h3>
    <ul class="al-meta">{meta}</ul>
    <div class="al-incw"><p class="al-incl">{t["c_inc"]}</p><ul class="al-inc">{inc}</ul></div>
    {btn(t["c_btn"], "al-btn w")}
    <ul class="al-safe">{safe}</ul>
  </div>
  {al_reviews(t, lang)}
  <span class="al-sp">{t["sp"]}</span>
</aside></section><!--/psx-->
'''
    return dict(banner=banner, offer=offer, rail=rail, closer=closer)


def rollout_blocks(lang):
    """banner, offer, rail, closer: same order as partner_preview.blocks(), for scripts/partner_cta_rollout.py."""
    b = blocks(lang)
    return b["banner"], b["offer"], b["rail"], b["closer"]


if __name__ == "__main__":
    # the guides themselves are written by scripts/partner_cta_rollout.py (Boquete guides get these blocks)
    body = CSS[CSS.index(">") + 1:CSS.rindex("</style>")].strip()
    (P / "css/altieri-cta.css").write_text("/* Altieri sponsor blocks. Built by design/partner-cta/altieri_preview.py; do not edit by hand. */\n" + body + "\n")
    print("wrote public/css/altieri-cta.css; now run scripts/partner_cta_rollout.py")
