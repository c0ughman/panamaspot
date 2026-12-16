"""Put the Panamá Spot Partners boxes on every V2 guide, English and Spanish (live 2026-12-03).

Replaces the E-Valley Bikes boxes (removed completely: blocks, stylesheet, click tracking) and adds the
partner boxes in the same four places on every guide that uses the V2 template:
  banner (end of section 1), offer (end of section 3), rail (under "Need to know", trimmed to 3 bullets),
  closer (after the photo gallery; with no gallery, just above "Keep exploring"; else before the footer).
  So the closer always sits above "Keep exploring", on every guide.
Boquete guides (by breadcrumb) carry the sponsor Altieri Specialty Coffee instead: design/partner-cta/altieri_preview.py,
linking to the booking page /book/altieri or /es/reservar/altieri (design/partner-cta/altieri_book.py). See ALTIERI_ON.
English guides link to /partners, Spanish guides get the Spanish boxes and link to /es/partners.
The box markup comes from scripts/partner_preview.py (blocks(), the approved copy and photos), so the
live boxes are exactly the ones approved in the previews.
A click listener sends a GA4 event `partner_cta_click` {placement, page_lang}.

Idempotent: everything it adds sits between psx markers and is stripped before re-inserting.
Old-template pages (no <header class="hero">) are skipped on purpose (owner, 2026-12-03).

Usage:
  python3 scripts/partner_cta_rollout.py --list          # pages that qualify
  python3 scripts/partner_cta_rollout.py --dry           # count what would change, change nothing
  python3 scripts/partner_cta_rollout.py                 # apply
  python3 scripts/partner_cta_rollout.py --page=articles/x.html   # one page (repeatable)
  python3 scripts/partner_cta_rollout.py --strip         # remove the partner boxes again
"""
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUB = ROOT / "public"
_spec = importlib.util.spec_from_file_location("partner_preview", ROOT / "scripts/partner_preview.py")
PP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PP)

# Sponsor: Altieri Specialty Coffee has every Boquete guide (free month from 2026-12-16). Set to False and run again
# to put our own partner boxes back.
ALTIERI_ON = True
_spec = importlib.util.spec_from_file_location("altieri_preview", ROOT / "design/partner-cta/altieri_preview.py")
AL = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(AL)

KNOW_MAX = 3   # "Need to know" keeps 3 bullets on every guide so the box sits high (owner, 2026-12-03)
KEYS = ("banner", "offer", "rail", "closer")

# E-Valley (removed): blocks, stylesheet, tracking, and the old inline CSS pair
EVX = [(f"<!--evx:{k}-->", "<!--/evx-->") for k in KEYS] + [("<!--evx:css-->", "<!--/evx:css-->"), ("<!--evx:js-->", "<!--/evx:js-->"),
                                                            ("/* evx:css */", "/* /evx:css */")]
# Partner boxes (ours): each block carries its own <!--psx:key--> ... <!--/psx--> markers
PSX = [(f"<!--psx:{k}-->", "<!--/psx-->") for k in KEYS] + [("<!--psx:css-->", "<!--/psx:css-->"), ("<!--psx:js-->", "<!--/psx:js-->")]

CSS_HREF = "/css/partner-cta.css"
# non-blocking: the boxes never sit in the first screen, so the page paints without waiting for this file
CSS_TAG = ('<link rel="stylesheet" href="' + CSS_HREF + '" media="print" onload="this.media=\'all\'">'
           '<noscript><link rel="stylesheet" href="' + CSS_HREF + '"></noscript>')
TRACK = ('<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest(".psx a[href]");'
         'if(!a||typeof gtag!=="function")return;var x=a.closest(".psx"),m=x&&x.className.match(/ps-(banner|offer|rail|closer)/);'
         'gtag("event","partner_cta_click",{placement:m?m[1]:"",page_lang:document.documentElement.lang||"",link_url:a.href,transport_type:"beacon"})});</script>')


# Altieri's stylesheet and fonts, also non-blocking, on top of ours (the .psx base rules are shared)
AL_FONTS = "https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;600;700&family=Outfit:wght@300;400;500;600;700&display=swap"
AL_CSS_TAG = CSS_TAG + "".join(
    f'<link rel="stylesheet" href="{h}" media="print" onload="this.media=\'all\'"><noscript><link rel="stylesheet" href="{h}"></noscript>'
    for h in ("/css/altieri-cta.css", AL_FONTS))
AL_TRACK = ('<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href$=\\"/altieri\\"]");'
            'if(!a||typeof gtag!=="function")return;var x=a.closest(".al"),m=x&&x.className.match(/al-(banner|offer|rail|closer)/);'
            'gtag("event","altieri_cta_click",{placement:m?m[1]:"text",page_lang:document.documentElement.lang||"",link_url:a.href,transport_type:"beacon"})});</script>')


def sponsor(html):
    """'altieri' for a guide filed under Boquete in its breadcrumb, else None (our own partner boxes)."""
    m = re.search(r'<nav class="crumbs"[^>]*>(.*?)</nav>', html, re.S)
    return "altieri" if ALTIERI_ON and m and re.search(r'href="(?:/es)?/articles/boquete"', m[1]) else None


def pages():
    out = []
    for f in sorted(PUB.glob("articles/*.html")) + sorted(PUB.glob("es/articles/*.html")):
        rel = str(f.relative_to(PUB))
        if '<header class="hero">' in f.read_text():
            out.append((f, rel, "es" if rel.startswith("es/") else "en"))
    return out


def strip(html, pairs):
    for a, b in pairs:
        html = re.sub(re.escape(a) + r".*?" + re.escape(b) + r"\n?", "", html, flags=re.S)
    return html


def apply(html, lang):
    html = strip(strip(html, EVX), PSX)
    al = sponsor(html) == "altieri"
    b, o, r, c = AL.rollout_blocks(lang) if al else PP.blocks(PP.GENERIC if lang == "en" else PP.GENERIC_ES, lang)
    html = html.replace("</head>", "<!--psx:css-->" + (AL_CSS_TAG if al else CSS_TAG) + "<!--/psx:css-->\n</head>", 1)
    starts = [m.start() for m in re.finditer(r'<section class="sec"', html)]
    if len(starts) < 4:
        raise ValueError("fewer than 4 sections")
    # offer before section 4, banner before section 2 (later position first, so the earlier index stays valid)
    html = html[:starts[3]] + o + html[starts[3]:]
    html = html[:starts[1]] + b + html[starts[1]:]
    i = html.index('<div class="know">')
    k = html.index("</ul>", i)
    lis = re.findall(r"<li>.*?</li>", html[i:k], re.S)
    if len(lis) > KNOW_MAX:
        ul = html.index("<ul>", i) + len("<ul>")
        html = html[:ul] + "".join(lis[:KNOW_MAX]) + html[k:]
    j = html.index("</div>", html.index("</ul>", i)) + len("</div>")
    html = html[:j] + r + html[j:]
    # closer: after the photo gallery; on guides without one, still above "Keep exploring" (same order
    # as every other guide), and only before the footer when there is neither
    g = html.find('<section class="band gband">')
    x = html.find('<section class="wrap band"><div class="explore">')
    j = html.index("</section>", g) + len("</section>") if g >= 0 else x if x >= 0 else html.index("<footer")
    html = html[:j] + c + html[j:]
    html = html.replace("</body>", "<!--psx:js-->" + (AL.JS + AL_TRACK if al else TRACK) + "<!--/psx:js-->\n</body>", 1)
    for key in KEYS:
        assert html.count(f"<!--psx:{key}-->") == 1, key
    # no E-Valley box, stylesheet or tracking left (E-Valley named in the article text or sources is editorial, not a box)
    assert not re.search(r'<!--evx:|evalley-cta|class="evx|evalley_whatsapp_click', html), "E-Valley box left on page"
    return html


if __name__ == "__main__":
    args = set(sys.argv[1:])
    ps = pages()
    if "--list" in args:
        for _, rel, lang in ps:
            print(lang, rel)
        print(len(ps), "pages")
        sys.exit()
    only = [x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--page=")]
    if only:
        ps = [t for t in ps if t[1] in only]
    n, failed = 0, []
    for f, rel, lang in ps:
        html = f.read_text()
        try:
            new = strip(html, PSX) if "--strip" in args else apply(html, lang)
        except (ValueError, AssertionError) as e:
            failed.append(f"{rel}: {e}")
            continue
        if new != html:
            n += 1
            if "--dry" not in args:
                f.write_text(new)
    print(("would change" if "--dry" in args else "changed"), n, "of", len(ps), "pages")
    if failed:
        print("REFUSED:", *failed, sep="\n  ")
        sys.exit(1)
