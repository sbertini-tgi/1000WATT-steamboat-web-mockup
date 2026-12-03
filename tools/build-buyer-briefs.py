#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build-buyer-briefs — the "Read the brief" drill-downs off the home page's
Who's Looking Right Now carousel.

Run from the repo root after editing tools/buyer-briefs.json:

    python3 tools/build-buyer-briefs.py
    python3 tools/review-manifest.py      # relists the pages in review.html

Writes docs/brief-<slug>.html for every brief, and rewrites the carousel
cards in docs/index.html between the BRIEF CARDS markers so the cards and
the pages never drift apart. Copy comes from the branding agency's mockup
(steamboat-group-living.base44.app/stories/<slug>).
"""
import os, re, json, html, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
BRIEFS = json.load(open(os.path.join(ROOT, "tools", "buyer-briefs.json"), encoding="utf-8"))["briefs"]


def e(s):
    return html.escape(str(s), quote=True)


def page_name(b):
    return "brief-%s.html" % b["slug"]


NAV = """    <nav class="nav">
      <div class="nav__brand">
        <a href="index.html"><img class="nav__logo" src="assets/svg/logo.svg" alt="The Group" /></a>
        <span class="nav__loc">Steamboat Springs, CO</span>
      </div>
      <div class="nav__links">
        <a href="index.html#agents">The People</a>
        <a href="index.html#buyers">Buyers Now</a>
        <a href="index.html#life">Lifestyle</a>
        <a href="index.html#guides">How We Work</a>
        <a href="index.html#ready">Search</a>
      </div>
    </nav>"""

FOOTER = """  <footer class="footer footer--home" id="footer" data-review="Footer">
    <div class="footer__box">
      <hr class="footer__rule" />
      <div class="footer__inner">
      <a href="about-the-group-steamboat.html">About Us</a>
      <a href="privacy-policy.html">Privacy</a>
      <a href="contact.html">Contact</a>
      <a href="readme.html">Readme</a>
      </div>
      <hr class="footer__rule" />
      <div class="footer__fine">
        <p class="footer__copy">© 2026 The Group Real Estate LLC. All rights reserved.</p>
        <p class="footer__disc">Information deemed reliable but not guaranteed by the MLS. The data relating to real estate for sale on this web site comes in part from Information and Real Estate Services, LLC under Summit MLS Rules, and is provided for limited non-commercial use. Information is provided exclusively for consumers' personal use and may not be used for any purpose other than to identify prospective properties consumers may be interested in purchasing. Real estate listings held by other brokerage firms are included in this site and detailed information about them includes the name of the listing brokers. Listing broker has attempted to offer accurate data, but buyers are advised to confirm all items. Listing data is updated every 15 minutes or less. Before purchasing investment property be sure to consult with your legal and tax advisor. The Group, Real Estate LLC cannot make any guarantees about return on investment.</p>
      </div>
    </div>
  </footer>"""

SHARE_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">'
              '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/>'
              '<path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg>')


def agent_html(b):
    if b.get("agentHref"):
        return '<a class="brief__agent" href="%s">%s</a>' % (e(b["agentHref"]), e(b["agent"]))
    return '<span class="brief__agent brief__agent--plain">%s</span>' % e(b["agent"])


def mailto(b, n):
    subject = "Buyer brief: %s" % b["title"]
    body = ("A buyer The Group is representing in Steamboat Springs:\n\n"
            "%s\n%s\n\nBudget: %s · Timeline: %s\nMust-haves: %s\n\n"
            "Full brief: https://sbertini-tgi.github.io/1000WATT-steamboat-web-mockup/%s"
            % (b["title"], b["desc"], b["budget"], b["timeline"], ", ".join(b["mustHaves"]), page_name(b)))
    q = lambda s: html.escape(urllib.parse.quote(s, safe=""), quote=True)
    return "mailto:?subject=%s&amp;body=%s" % (q(subject), q(body))


def page(i, b):
    n = i + 1
    prev_b = BRIEFS[i - 1]
    next_b = BRIEFS[(i + 1) % len(BRIEFS)]
    facts = [("Coming from", b["from"], ""), ("Deal type", b["dealType"], ""),
             ("Budget", b["budget"], " brief__v--gold"), ("Timeline", b["timeline"], "")]
    facts_html = "\n".join(
        '          <div class="brief__fact"><p class="mini-label">%s</p><p class="brief__v%s">%s</p></div>'
        % (e(k), cls, e(v)) for k, v, cls in facts)
    musts = "\n".join('            <li>%s</li>' % e(m) for m in b["mustHaves"])

    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="robots" content="noindex, nofollow, noarchive, noimageindex" />
  <title>{title} — Buyer Brief — The Group, Steamboat Springs</title>
  <meta name="description" content="{desc}" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Inter:wght@300;400;500&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="css/styles.css" />
  <link rel="stylesheet" href="css/guide-page.css" />
  <link rel="stylesheet" href="css/review.css" />
</head>
<body>
  <!-- Generated by tools/build-buyer-briefs.py from tools/buyer-briefs.json. Edit those, not this. -->

  <!-- ============================ PAGE HEADER ============================ -->
  <div class="pagehead pagehead--slim" id="s-page-header" data-review="Page header">
{nav}
    <div class="pagehead__inner">
      <a class="crumb" href="index.html#buyers"><span>&larr;</span> Buyers Now</a>
    </div>
  </div>

  <!-- ============================ BRIEF ============================ -->
  <section class="section brief bg-cream" id="s-buyer-brief" data-review="Buyer Brief">
    <div class="container">
      <div class="brief__top">
        <p class="eyebrow">Buyer Brief</p>
        <p class="brief__no">No. {no:02d}</p>
      </div>
      <h1 class="h1 brief__title">{title}</h1>
      <p class="brief__desc">{desc}</p>
      <p class="brief__rep"><span class="mini-label">Represented by</span> {agent}</p>

      <div class="brief__facts">
{facts}
      </div>

      <div class="brief__musts">
        <p class="mini-label">Must-haves</p>
        <ul>
{musts}
        </ul>
      </div>

      <div class="brief__share">
        <div>
          <p class="mini-label">Share this brief</p>
          <p class="brief__share-copy">Know an agent or a seller with a property that fits? Pass it along.</p>
        </div>
        <a class="brief__share-btn" href="{mailto}">{share_icon} Share by email</a>
      </div>
    </div>
  </section>

  <!-- ============================ INQUIRY FORM ============================ -->
  <section class="section inquire bg-white" id="s-have-a-property" data-review="Have a Property">
    <div class="container">
      <div class="inquire__grid">
        <div class="inquire__intro">
          <p class="eyebrow">Have what they're looking for?</p>
          <h2 class="h2">Have a property <br class="brk" />for our client?</h2>
          <p class="lede">Agents and owners alike are welcome. Tell us what you have and why it suits. The Group reviews every inquiry and connects the right matches.</p>
        </div>

        <form class="form" onsubmit="return false">
          <input type="hidden" name="brief" value="{slug}" />
          <div class="field">
            <label for="f-name">Your name *</label>
            <input id="f-name" type="text" placeholder="Jane Agent" />
          </div>
          <div class="field">
            <label for="f-brok">Brokerage</label>
            <input id="f-brok" type="text" placeholder="Independent / Sotheby's / etc." />
          </div>
          <div class="field">
            <label for="f-email">Email *</label>
            <input id="f-email" type="email" placeholder="you@brokerage.com" />
          </div>
          <div class="field">
            <label for="f-phone">Phone</label>
            <input id="f-phone" type="tel" placeholder="Optional" />
          </div>
          <div class="field field--full">
            <label for="f-link">Property link</label>
            <input id="f-link" type="url" placeholder="A listing URL, if you have one" />
          </div>
          <div class="field field--full">
            <label for="f-fits">What you have that fits *</label>
            <textarea id="f-fits" placeholder="Tell us about the property and why it suits this buyer."></textarea>
          </div>
          <div class="form__submit">
            <button class="pill-btn" type="submit">Submit inquiry <span>→</span></button>
          </div>
        </form>
      </div>
    </div>
  </section>

  <!-- ============================ MORE BRIEFS ============================ -->
  <section class="section section--tight bg-cream" id="s-more-briefs" data-review="More Briefs">
    <div class="container">
      <nav class="brief-pager" aria-label="Other buyer briefs">
        <a class="brief-pager__link" href="{prev_href}">
          <span class="mini-label">&larr; Previous brief</span>
          <span class="h3">{prev_title}</span>
        </a>
        <a class="brief-pager__link brief-pager__link--next" href="{next_href}">
          <span class="mini-label">Next brief &rarr;</span>
          <span class="h3">{next_title}</span>
        </a>
      </nav>
    </div>
  </section>

  <!-- ============================ FOOTER ============================ -->
{footer}

  <!-- Review overlay: add ?review=1 to any page to switch it on -->
  <script src="js/review-manifest.js" defer></script>
  <script src="js/review.js" defer></script>

</body>
</html>
""".format(title=e(b["title"]), desc=e(b["desc"]), nav=NAV, no=n, agent=agent_html(b),
           facts=facts_html, musts=musts, mailto=mailto(b, n), share_icon=SHARE_ICON,
           slug=e(b["slug"]), prev_href=page_name(prev_b), prev_title=e(prev_b["title"]),
           next_href=page_name(next_b), next_title=e(next_b["title"]), footer=FOOTER)


def card(i, b):
    return """        <!-- {no:02d} -->
        <article class="card">
          <p class="card__no">No. {no:02d}</p>
          <h3 class="h3 card__title">{title}</h3>
          <p class="card__desc">{desc}</p>
          <div class="card__foot">
            <div class="card__row">
              <span class="card__price">{budget}</span>
              <a class="link-gold" href="{href}">Read the brief <span>→</span></a>
            </div>
            <div class="card__rule"></div>
            <p class="card__rep">Represented by <b>{agent}</b></p>
          </div>
        </article>""".format(no=i + 1, title=e(b["title"]), desc=e(b["desc"]), budget=e(b["budget"]),
                             href=page_name(b), agent=e(b["agent"]))


def update_home():
    path = os.path.join(DOCS, "index.html")
    src = open(path, encoding="utf-8").read()
    start, end = "<!-- BRIEF CARDS:START (tools/build-buyer-briefs.py) -->", "<!-- BRIEF CARDS:END -->"
    if start not in src:
        raise SystemExit("index.html: BRIEF CARDS markers not found")
    cards = "\n".join(card(i, b) for i, b in enumerate(BRIEFS))
    new = re.sub(re.escape(start) + r".*?" + re.escape(end),
                 lambda m: start + "\n" + cards + "\n        " + end, src, flags=re.S)
    if new != src:
        open(path, "w", encoding="utf-8").write(new)
        print("updated docs/index.html cards")


def main():
    for i, b in enumerate(BRIEFS):
        out = os.path.join(DOCS, page_name(b))
        open(out, "w", encoding="utf-8").write(page(i, b))
        print("wrote docs/%s" % page_name(b))
    update_home()


if __name__ == "__main__":
    main()
