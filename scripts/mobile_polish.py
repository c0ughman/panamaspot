#!/usr/bin/env python3
"""Phone fixes for the shared guide CSS (the "Keep exploring" cards and wide tables).

Every guide inlines the V2 page CSS in a <style> block, so a CSS fix has to be written into each
page. This script appends one marked block at the end of that <style> (on the
destination hubs, the <style> that holds the bento rules) and is idempotent: the block sits
between /* ps:mobile */ markers and is replaced on every run.

The same block lives in the pipeline template (panamaspot-seo/seo_v2/templates/ps_page.html), so new
pages ship with it. `--check` fails if the template copy differs from this one.

  python3 scripts/mobile_polish.py              # patch public/articles + public/es/articles
  python3 scripts/mobile_polish.py PAGE.html …  # patch only these pages
  python3 scripts/mobile_polish.py --check      # template and every guide carry the current block
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT.parent / "panamaspot-seo/seo_v2/templates/ps_page.html"

START, END = "/* ps:mobile */", "/* /ps:mobile */"
CSS = START + """
/* Phones: "Keep exploring" cards size to their text, so nothing is clipped (arrow button, long titles)
   and every photo keeps a real frame; tables scroll inside their box with a soft edge as the hint */
.bt > .ph { background-color: var(--beige-2, #f5f5f3); }
@media (max-width: 560px) {
  .bx { grid-template-rows: auto minmax(250px, auto) auto; }
  .t-a { grid-template-rows: auto 190px; }
  .t-b { grid-template-rows: minmax(110px, 1fr) auto; }
  .t-c { grid-template-rows: auto auto; align-content: space-between; }
  .t-c .tx { min-height: 0; overflow: visible; }
  .t-c p { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 3; line-clamp: 3; overflow: hidden; }
  .t-c .go { flex: none; }
  .band-h { margin-bottom: 18px; }
}
@media (max-width: 760px) {
  .tbl { -webkit-overflow-scrolling: touch; overscroll-behavior-x: contain;
    background: linear-gradient(90deg, var(--white, #fff) 30%, rgba(255,255,255,0)) left / 28px 100% no-repeat local,
      linear-gradient(270deg, var(--white, #fff) 30%, rgba(255,255,255,0)) right / 28px 100% no-repeat local,
      radial-gradient(farthest-side at 0 50%, rgba(5,24,63,.16), rgba(5,24,63,0)) left / 10px 100% no-repeat scroll,
      radial-gradient(farthest-side at 100% 50%, rgba(5,24,63,.16), rgba(5,24,63,0)) right / 10px 100% no-repeat scroll; }
}
""" + END
BLOCK_RE = re.compile(re.escape(START) + r".*?" + re.escape(END) + r"\n?", re.S)


def apply(html: str) -> str:
    """Put the current block at the end of the <style> that holds the V2 page CSS (the .bx rules)."""
    html = BLOCK_RE.sub("", html)
    for m in re.finditer(r"<style>(.*?)</style>", html, re.S):
        if ".bx {" in m[1]:
            j = m.end(1)
            return html[:j] + CSS + "\n" + html[j:]
    raise AssertionError("no V2 page CSS (.bx) in any <style>")


def pages():
    return sorted((ROOT / "public/articles").glob("*.html")) + sorted((ROOT / "public/es/articles").glob("*.html"))


def main(args):
    if args[:1] == ["--check"]:
        bad = [p for p in pages() if CSS not in p.read_text()]
        if TEMPLATE.exists() and CSS not in TEMPLATE.read_text():
            bad.append(TEMPLATE)
        print("ok" if not bad else "missing or stale in:\n  " + "\n  ".join(map(str, bad)))
        return 1 if bad else 0
    targets = [Path(a) for a in args] or pages()
    changed = 0
    for p in targets:
        old = p.read_text()
        new = apply(old)
        if new != old:
            p.write_text(new)
            changed += 1
    print(f"mobile polish: {changed} of {len(targets)} pages updated")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
