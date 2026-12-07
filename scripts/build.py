#!/usr/bin/env python3
"""Static site builder for forgelifts.com.au.

Run:  python3 scripts/build.py
Writes index.html, services/*.html, quote.html, privacy.html, terms.html,
404.html, sitemap.xml and robots.txt into the repo root.

Shared header/footer and the minified CSS (inlined into every page) live here,
so a change to the nav or footer only needs to be made once.
Edit page copy in PAGES below or in scripts/content/home.html.
"""
import html, json, os, re, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://www.forgelifts.com.au'
BRAND = 'Forge Lift Forklifts'
# TODO: replace with the real number (both display and tel: forms)
PHONE = '1300 FOR LIFT'
PHONE_TEL = '1300000000'
EMAIL = 'info@forgelifts.com.au'
TODAY = datetime.date.today().isoformat()

ARROW = '<svg viewBox="0 0 20 20" fill="none" width="18" aria-hidden="true"><path d="M4 10h12M11 5l5 5-5 5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
PHONE_ICON = '<svg viewBox="0 0 18 18" fill="none" width="{w}" aria-hidden="true"><path d="M2 3.5A1.5 1.5 0 013.5 2h.7c.5 0 .95.33 1.1.82l.7 2.4a1.1 1.1 0 01-.26 1.1L4.7 7.3c1.1 2.2 3.2 4.3 5.4 5.4l1.0-1.04a1.1 1.1 0 011.1-.26l2.4.7c.49.15.82.6.82 1.1v.7A1.5 1.5 0 0113.9 15.5C7.3 15.5 2 10.2 2 3.5z" stroke="currentColor" stroke-width="1.6"/></svg>'

# ---------------------------------------------------------------- CSS
FONT_FACE = """
@font-face{font-family:'Inter';font-style:normal;font-weight:400 700;font-display:swap;src:url(/fonts/inter-var-latin.woff2) format('woff2')}
@font-face{font-family:'Barlow Condensed';font-style:normal;font-weight:700;font-display:swap;src:url(/fonts/barlow-condensed-700.woff2) format('woff2')}
@font-face{font-family:'Barlow Condensed';font-style:normal;font-weight:800;font-display:swap;src:url(/fonts/barlow-condensed-800.woff2) format('woff2')}
@font-face{font-family:'Barlow Condensed';font-style:normal;font-weight:900;font-display:swap;src:url(/fonts/barlow-condensed-900.woff2) format('woff2')}
"""

def minify_css(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    css = re.sub(r'\s+', ' ', css)
    css = re.sub(r'\s*([{};:,>])\s*', r'\1', css)
    css = css.replace(';}', '}')
    return css.strip()

CSS = minify_css(FONT_FACE + open(os.path.join(ROOT, 'styles.css')).read())

# ---------------------------------------------------------------- shared parts
def esc(s):
    return html.escape(s, quote=True)

def head(p):
    title, desc, path = p['title'], p['desc'], p['path']
    assert 120 <= len(desc) <= 158, f"meta description length {len(desc)} for {path}: {desc}"
    canonical = SITE + path
    robots = 'noindex, follow' if p.get('noindex') else 'index, follow, max-image-preview:large'
    preload = ''
    if p.get('preload_img'):
        src, srcset = p['preload_img']
        preload = f'<link rel="preload" as="image" href="{src}"' + (f' imagesrcset="{srcset}" imagesizes="100vw"' if srcset else '') + ' fetchpriority="high" />\n  '
    ld = ''.join(f'\n  <script type="application/ld+json">{json.dumps(x, separators=(",", ":"))}</script>' for x in p.get('jsonld', []))
    og_img = SITE + '/img/og-forge-lift-forklifts.jpg'
    return f'''<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}" />
  <meta name="robots" content="{robots}" />
  <link rel="canonical" href="{canonical}" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="{BRAND}" />
  <meta property="og:locale" content="en_AU" />
  <meta property="og:title" content="{esc(p.get('og_title', title))}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:image" content="{og_img}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="theme-color" content="#1B3058" />
  <link rel="icon" type="image/png" href="/favicon.png" />
  <link rel="preload" href="/fonts/inter-var-latin.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="preload" href="/fonts/barlow-condensed-900.woff2" as="font" type="font/woff2" crossorigin />
  {preload}<style>{CSS}</style>{ld}
</head>
<body>
'''

def nav(home=False):
    quote = '#quote' if home else '/quote'
    return f'''
  <div class="util">
    <div class="container util-inner">
      <span class="util-left">
        <svg viewBox="0 0 20 20" fill="none" width="14" aria-hidden="true"><circle cx="10" cy="10" r="7.5" stroke="currentColor" stroke-width="1.6"/><path d="M10 5.5V10l3 2" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
        24/7 breakdown line: technicians on call across Victoria
      </span>
      <span class="util-right">
        <a href="mailto:{EMAIL}">{EMAIL}</a>
        <span>Dandenong, VIC</span>
      </span>
    </div>
  </div>
  <nav class="nav" id="nav" aria-label="Main">
    <div class="container nav-inner">
      <a href="/" class="logo" aria-label="{BRAND} home">
        <img src="/logo.webp" alt="{BRAND}" width="104" height="52" />
      </a>
      <ul class="nav-links">
        <li><a href="/services">Services</a></li>
        <li><a href="/services/electric-forklift-hire-melbourne">Electric Hire</a></li>
        <li><a href="/services/short-term-forklift-hire-melbourne">Short Term Hire</a></li>
        <li><a href="/services/forklift-servicing-melbourne">Servicing</a></li>
        <li><a href="/#fleet">Fleet</a></li>
        <li><a href="/#about">About</a></li>
        <li><a href="/blog/how-to-choose-a-forklift">Resources</a></li>
      </ul>
      <div class="nav-right">
        <a href="tel:{PHONE_TEL}" class="nav-phone">
          <span class="nav-phone-ic">{PHONE_ICON.format(w=18)}</span>
          <span class="nav-phone-txt"><small>Call us 24/7</small><strong>{PHONE}</strong></span>
        </a>
        <a href="{quote}" class="btn btn-primary">Get a Quote</a>
      </div>
      <button class="hamburger" id="hamburger" aria-label="Menu" aria-expanded="false" aria-controls="mobileMenu">
        <span></span><span></span><span></span>
      </button>
    </div>
    <div class="mobile-menu" id="mobileMenu">
      <a href="/services" class="mob-link">Services</a>
      <a href="/services/electric-forklift-hire-melbourne" class="mob-link">Electric forklift hire</a>
      <a href="/services/short-term-forklift-hire-melbourne" class="mob-link">Short term forklift hire</a>
      <a href="/services/forklift-servicing-melbourne" class="mob-link">Forklift servicing</a>
      <a href="/#fleet" class="mob-link">Fleet</a>
      <a href="/blog/how-to-choose-a-forklift" class="mob-link">Resources</a>
      <a href="tel:{PHONE_TEL}" class="btn btn-navy">Call {PHONE}</a>
      <a href="{quote}" class="btn btn-primary mob-link">Get a Quote</a>
    </div>
  </nav>
'''

def footer():
    return f'''
  <footer class="footer">
    <div class="container">
      <div class="footer-top">
        <div class="footer-brand">
          <span class="logo-chip"><img src="/logo.webp" alt="{BRAND} logo" width="104" height="52" loading="lazy" /></span>
          <p>Melbourne's independent forklift specialists since 2009. Forklift hire, sales, buy-backs and servicing across Victoria.</p>
        </div>
        <div class="footer-cols">
          <div class="fcol"><h2 class="h5">Services</h2>
            <a href="/services/electric-forklift-hire-melbourne">Electric Forklift Hire</a>
            <a href="/services/reach-truck-hire-melbourne">Reach Truck Hire</a>
            <a href="/services/rough-terrain-forklift-hire-melbourne">Rough Terrain Forklift Hire</a>
            <a href="/services/short-term-forklift-hire-melbourne">Short Term Forklift Hire</a>
            <a href="/services/sell-my-forklift-melbourne">Sell Your Forklift</a>
            <a href="/services/forklift-servicing-melbourne">Forklift Servicing</a>
            <a href="/services">All Services</a>
          </div>
          <div class="fcol"><h2 class="h5">Resources</h2>
            <a href="/blog/forklift-hire-cost-australia">Forklift Hire Cost Guide</a>
            <a href="/blog/how-to-choose-a-forklift">How to Choose a Forklift</a>
            <a href="/quote">Get a Free Quote</a>
          </div>
          <div class="fcol"><h2 class="h5">Contact</h2>
            <a href="tel:{PHONE_TEL}">{PHONE}</a>
            <a href="mailto:{EMAIL}">{EMAIL}</a>
            <span>Dandenong, VIC</span>
            <span>Melbourne &amp; regional Victoria</span>
          </div>
        </div>
      </div>
      <div class="footer-bottom">
        <p>&copy; {datetime.date.today().year} Forge Lift Forklifts Pty Ltd</p>
        <div><a href="/privacy">Privacy Policy</a><a href="/terms">Terms of Use</a></div>
      </div>
    </div>
  </footer>

  <a href="tel:{PHONE_TEL}" class="call-fab" aria-label="Call {PHONE}">{PHONE_ICON.format(w=22)}</a>
  <script src="/script.js" defer></script>
</body>
</html>
'''

def big_call():
    return f'''<a href="tel:{PHONE_TEL}" class="big-call">
          <span class="big-call-ic">{PHONE_ICON.format(w=24)}</span>
          <span><small>Call now, 24/7</small><strong>{PHONE}</strong></span>
        </a>'''

def quote_form(h='h3'):
    return f'''<form class="qform reveal" id="quoteForm" data-form="full" data-delay="100">
        <{h} class="qform-title">Free quote request</{h}>
        <div style="position:absolute;left:-9999px" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off" /></label></div>
        <div class="frow">
          <div class="fg"><label for="name">Name *</label><input type="text" id="name" name="name" placeholder="John Smith" required autocomplete="name" /></div>
          <div class="fg"><label for="company">Company</label><input type="text" id="company" name="company" placeholder="Acme Logistics" autocomplete="organization" /></div>
        </div>
        <div class="frow">
          <div class="fg"><label for="phone">Phone *</label><input type="tel" id="phone" name="phone" placeholder="04XX XXX XXX" required autocomplete="tel" /></div>
          <div class="fg"><label for="email">Email *</label><input type="email" id="email" name="email" placeholder="john@company.com.au" required autocomplete="email" /></div>
        </div>
        <div class="fg">
          <label for="service">Service required *</label>
          <select id="service" name="service" required>
            <option value="" disabled selected>Select a service</option>
            <option>Electric forklift hire</option>
            <option>LPG forklift hire</option>
            <option>Diesel forklift hire</option>
            <option>Reach truck hire</option>
            <option>Rough terrain forklift hire</option>
            <option>Short term forklift hire</option>
            <option>Buy a Forklift</option>
            <option>Sell My Forklift</option>
            <option>Forklift servicing</option>
            <option>Other enquiry</option>
          </select>
        </div>
        <div class="fg">
          <label for="message">Details</label>
          <textarea id="message" name="message" rows="4" placeholder="Machine type, capacity, duration, site location…"></textarea>
        </div>
        <button type="submit" class="btn btn-primary btn-full btn-lg">Send Enquiry</button>
        <p class="form-note">We typically respond within 1 hour during business hours.</p>
      </form>'''

def fill(s):
    return (s.replace('{{PHONE_TEL}}', PHONE_TEL).replace('{{PHONE}}', PHONE)
             .replace('{{BIG_CALL}}', big_call()).replace('{{QUOTE_FORM}}', quote_form()))

# ---------------------------------------------------------------- structured data
ORG = {
    '@context': 'https://schema.org', '@type': 'LocalBusiness', '@id': SITE + '/#business',
    'name': BRAND, 'url': SITE + '/', 'logo': SITE + '/logo.png', 'image': SITE + '/img/og-forge-lift-forklifts.jpg',
    'email': EMAIL, 'foundingDate': '2009',
    'description': 'Forklift hire, sales, buy-backs and servicing across Melbourne and regional Victoria.',
    'address': {'@type': 'PostalAddress', 'addressLocality': 'Dandenong', 'addressRegion': 'VIC', 'addressCountry': 'AU'},
    'areaServed': [{'@type': 'City', 'name': 'Melbourne'}, {'@type': 'State', 'name': 'Victoria'}],
    'openingHoursSpecification': {'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'], 'opens': '00:00', 'closes': '23:59'},
}

def crumbs_ld(items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(items)]}

def crumbs_html(items):
    parts = []
    for i, (n, u) in enumerate(items):
        parts.append(f'<a href="{u}">{esc(n)}</a>' if i < len(items) - 1 else f'<span aria-current="page" style="margin:0;color:inherit">{esc(n)}</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + '<span>/</span>'.join(parts) + '</nav>'

def faq_ld(faqs):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', a)}} for q, a in faqs]}

# ---------------------------------------------------------------- landing pages
SERVICES = {}  # slug -> short name for hub/related

def landing(p):
    slug = p['slug']
    path = f'/services/{slug}'
    q = 'quote?service=' + p['quote_service'].replace(' ', '%20')
    hero_img = f'/img/services_{slug}.webp'
    sec_img = f'/img/services_{slug}_{p["img2_desc"]}.webp'
    items = [('Home', '/'), ('Services', '/services'), (p['h1'], path)]
    body = [f'''
  <main>
  <section class="page-hero">
    <div class="container page-hero-inner">
      <div>
        {crumbs_html(items)}
        <h1>{esc(p['h1'])}</h1>
        <p class="lead">{p['intro']}</p>
        <div class="hero-btns">
          <a href="/{q}" class="btn btn-primary btn-lg">{esc(p['cta'])} {ARROW}</a>
          <a href="tel:{PHONE_TEL}" class="btn btn-outline-dark btn-lg">Call {PHONE}</a>
        </div>
        <ul class="ticks">{''.join(f'<li>{esc(t)}</li>' for t in p['ticks'])}</ul>
      </div>
      <div class="page-hero-img"><img src="{hero_img}" alt="{esc(p['alt1'])}" width="760" height="560" fetchpriority="high" /></div>
    </div>
  </section>
  <section class="lp">
    <div class="container">''']
    for i, s in enumerate(p['sections']):
        cls = 'lp-row'
        media = ''
        if s.get('img'):
            src, alt = (sec_img, p['alt2']) if not s.get('flip') else (f'/img/services_{slug}_{p["img3_desc"]}.webp', p['alt3'])
            media = f'<div class="lp-media"><img src="{src}" alt="{esc(alt)}" width="640" height="440" loading="lazy" decoding="async" /></div>'
            if s.get('flip'): cls += ' flip'
        else:
            cls += ' single'
        inner = f'<h2>{esc(s["h2"])}</h2>' + s['html']
        body.append(f'\n      <div class="{cls}"><div>{inner}</div>{media}</div>')
    body.append('\n    </div>\n  </section>')
    # how it works (reusable) + FAQ + related
    body.append(f'''
  <section class="lp section-light" style="padding-top:80px;padding-bottom:80px">
    <div class="container">
      <div class="lp-row single" style="max-width:none"><div>
        <h2>{esc(p.get('steps_h2', 'How it works'))}</h2>
        <div class="steps-mini">
          <div><b>01</b><h3>Tell us the job</h3><p>{esc(p['steps'][0])}</p></div>
          <div><b>02</b><h3>Quote within the hour</h3><p>{esc(p['steps'][1])}</p></div>
          <div><b>03</b><h3>{esc(p.get('step3_h', 'On site, same day'))}</h3><p>{esc(p['steps'][2])}</p></div>
        </div>
      </div></div>
    </div>
  </section>
  <section class="lp">
    <div class="container">
      <div class="faq">
        <h2>{esc(p['faq_h2'])}</h2>
        {''.join(f'<details><summary>{esc(qq)}</summary><p>{a}</p></details>' for qq, a in p['faqs'])}
      </div>
      <div style="margin-top:72px">
        <h2 style="font-size:34px;margin-bottom:20px">Related services</h2>
        <div class="related">{''.join(f'<a href="/services/{r}">{esc(SERVICES[r])}</a>' for r in p['related'])}</div>
      </div>
    </div>
  </section>
  <section class="cta-band">
    <div class="container">
      <div><h2>{esc(p['cta_h2'])}</h2><p>{esc(p['cta_p'])}</p></div>
      <div class="hero-btns"><a href="/{q}" class="btn btn-primary btn-lg">{esc(p['cta'])} {ARROW}</a><a href="tel:{PHONE_TEL}" class="btn btn-outline-light btn-lg">Call {PHONE}</a></div>
    </div>
  </section>
  </main>''')
    service_ld = {'@context': 'https://schema.org', '@type': 'Service', 'name': p['h1'], 'serviceType': p['service_type'],
                  'description': p['desc'], 'url': SITE + path, 'image': SITE + hero_img,
                  'provider': {'@id': SITE + '/#business'}, 'areaServed': {'@type': 'City', 'name': 'Melbourne'}}
    page = dict(path=path, title=p['title'], desc=p['desc'], preload_img=(hero_img, None),
                jsonld=[ORG, service_ld, crumbs_ld(items), faq_ld(p['faqs'])])
    return page, head(page) + nav() + ''.join(body) + footer()

LP = []

LP.append(dict(
    slug='electric-forklift-hire-melbourne', img3_desc='forklift-in-distribution-centre', alt3='LPG and electric forklifts working in a distribution centre', short='Electric Forklift Hire',
    title='Electric Forklift Hire Melbourne | Same-Day Delivery | Forge Lift Forklifts',
    desc='Electric forklift hire in Melbourne with same-day metro delivery. 1 to 5 tonne capacity, lift heights up to 9 m, Li-ion or lead acid. Daily to long-term hire.',
    h1='Electric Forklift Hire Melbourne', service_type='Electric forklift hire', quote_service='Electric forklift hire',
    intro='Electric forklift hire in Melbourne, delivered to your site the same day when you call before noon. Our electric fleet covers 1 to 5 tonne capacity with lift heights up to 9 metres. Hire by the day, week or month, with 24/7 breakdown support for the whole hire.',
    cta='Get an Electric Forklift Quote', ticks=['Same-day metro delivery', 'Li-ion or lead acid', 'Daily to long-term'],
    alt1='Electric forklift hire Melbourne – electric forklift ready for delivery', img2_desc='electric-forklift-in-warehouse-aisle',
    alt2='Yellow electric forklift working in a warehouse aisle',
    sections=[
        dict(h2='Quiet, zero-emission lifting for indoor sites', img=True, html='''<p>Electric forklifts produce no exhaust, so they are the standard choice for warehouses, cold stores and food-grade areas.</p>
        <ul class="lp-list"><li>No fumes, which keeps air clean in enclosed spaces.</li><li>Low noise for shared floors, retail backrooms and night shifts.</li><li>Lower running costs per hour than LPG or diesel for most indoor work.</li><li>Smooth, precise control for stacking and racking.</li></ul>'''),
        dict(h2='Electric forklift specs', html='''<p>Tell us your heaviest load and top racking height and we will match the machine.</p>
        <table class="spec-table"><tr><th>Capacity</th><td>1 – 5 tonne</td></tr><tr><th>Lift height</th><td>Up to 9 m</td></tr><tr><th>Battery</th><td>Lithium-ion or lead acid</td></tr><tr><th>Surfaces</th><td>Indoor and sealed outdoor</td></tr><tr><th>Hire terms</th><td>Daily, weekly, monthly or long term</td></tr><tr><th>Also available</th><td>Purchase, new or certified used</td></tr></table>'''),
        dict(h2='Choosing the right battery', html='''<p>The battery decides how the machine fits your shifts.</p>
        <ul class="lp-list"><li><strong>Lithium-ion</strong> suits multi-shift sites. It can be topped up during breaks and needs no watering.</li><li><strong>Lead acid</strong> suits single-shift work with one full charge overnight.</li></ul>
        <p>Not sure which you need? Tell us your shift pattern when you ask for a quote.</p>'''),
        dict(h2='Where electric forklifts work well', img=True, flip=True, html='''<ul class="lp-list"><li>Warehouses and distribution centres</li><li>Cold storage and food production</li><li>Retail, wholesale and back-of-house</li><li>Manufacturing floors</li><li>Container unloading at the dock</li></ul>
        <p>For high racking and narrow aisles, a <a href="/services/reach-truck-hire-melbourne">reach truck</a> may suit better.</p>'''),
    ],
    steps=['Send your load weight, lift height, site and hire length.', 'We match an electric forklift and send a clear price.', 'Book before noon and it can be on your metro site today.'],
    faq_h2='Electric forklift hire FAQs',
    faqs=[('How fast can you deliver an electric forklift?', 'Book before noon and we can deliver to most metro Melbourne sites the same day. Regional Victoria deliveries are scheduled with you.'),
          ('Do operators need a licence?', 'Yes. In Victoria, operating a forklift requires a current high risk work licence (LF class). We can point you to training providers if your team needs one.'),
          ('Can I hire an electric forklift long term?', 'Yes. Electric forklifts are available on daily, weekly, monthly and long-term hire. Longer terms are quoted to suit your operation.'),
          ('Can I use an electric forklift outside?', 'On sealed, even surfaces, yes. For gravel, mud or uneven ground, choose a rough terrain forklift.')],
    related=['reach-truck-hire-melbourne', 'short-term-forklift-hire-melbourne', 'forklift-servicing-melbourne'],
    cta_h2='Need an electric forklift today?', cta_p='Same-day delivery across metro Melbourne when you book before noon.'))

LP.append(dict(
    slug='reach-truck-hire-melbourne', img3_desc='electric-warehouse-forklift', alt3='Electric forklift working alongside reach trucks in a warehouse', short='Reach Truck Hire',
    title='Reach Truck Hire Melbourne | Up to 12 m Lift | Forge Lift Forklifts',
    desc='Reach truck hire in Melbourne for high-rack, narrow-aisle warehouses. 1 to 2.5 tonne capacity, lift up to 12 m, same-day metro delivery and 24/7 support.',
    h1='Reach Truck Hire Melbourne', service_type='Reach truck hire', quote_service='Reach truck hire',
    intro='Reach truck hire in Melbourne for high-rack, narrow-aisle warehouses. Our reach trucks lift 1 to 2.5 tonnes to heights of up to 12 metres. Book before noon for same-day delivery across metro Melbourne, on short or long-term hire.',
    cta='Get a Reach Truck Quote', ticks=['Lift up to 12 m', 'Narrow-aisle ready', 'Short or long-term'],
    alt1='Reach truck hire Melbourne – reach truck in a high-rack warehouse', img2_desc='high-racking-warehouse',
    alt2='Warehouse with high pallet racking served by a reach truck',
    sections=[
        dict(h2='Built for narrow aisles and high racking', img=True, html='''<p>A reach truck extends its forks forward into the racking, then pulls the load back over its base to travel. That lets it work in aisles too tight for a counterbalance forklift.</p>
        <ul class="lp-list"><li>Tighter turning, so you can run narrower aisles and store more per square metre.</li><li>Lift heights up to 12 metres for tall racking.</li><li>Electric drive, so it is quiet and fume-free indoors.</li></ul>'''),
        dict(h2='Reach truck specs', html='''<p>Send your aisle width and top beam height and we will match the right mast.</p>
        <table class="spec-table"><tr><th>Capacity</th><td>1 – 2.5 tonne</td></tr><tr><th>Lift height</th><td>Up to 12 m</td></tr><tr><th>Power</th><td>Electric</td></tr><tr><th>Environment</th><td>Indoor warehouse, smooth floors</td></tr><tr><th>Hire terms</th><td>Daily, weekly, monthly or long term</td></tr><tr><th>Also available</th><td>Purchase, new or certified used</td></tr></table>'''),
        dict(h2='When a reach truck makes sense', img=True, flip=True, html='''<ul class="lp-list"><li>Racking above 6 metres.</li><li>Aisles too narrow for a counterbalance forklift.</li><li>Stock build-ups before peak season.</li><li>Covering a reach truck that is off the floor for repairs.</li><li>New warehouse fit-outs while you decide what to buy.</li></ul>'''),
        dict(h2='Floors, racking and operators', html='''<p>Reach trucks need a smooth, level floor to work safely at height. Let us know about any slopes, dock plates or floor joins on your site.</p>
        <p>Operators need a current high risk work licence for forklift operation. Ask us if you are unsure what your team needs.</p>'''),
    ],
    steps=['Send your aisle width, top beam height and heaviest pallet.', 'We match a reach truck and mast, then send a clear price.', 'Book before noon and it can be on your metro site today.'],
    faq_h2='Reach truck hire FAQs',
    faqs=[('What is the difference between a reach truck and a forklift?', 'A reach truck is a type of forklift built for warehouses. Its forks extend into the racking, so it can work in narrower aisles and lift higher than most counterbalance forklifts.'),
          ('How high can your reach trucks lift?', 'Our reach trucks lift to heights of up to 12 metres. The right mast depends on your top beam height and load weight.'),
          ('Can I hire a reach truck for one week?', 'Yes. Reach trucks are available on daily, weekly, monthly and long-term hire.'),
          ('Do you deliver reach trucks outside Melbourne?', 'Yes. We cover metro Melbourne with same-day delivery when you book before noon, and schedule regional Victoria deliveries with you.')],
    related=['electric-forklift-hire-melbourne', 'short-term-forklift-hire-melbourne', 'forklift-servicing-melbourne'],
    cta_h2='Need a reach truck this week?', cta_p='Send your aisle width and racking height. We reply within the hour.'))

LP.append(dict(
    slug='rough-terrain-forklift-hire-melbourne', img3_desc='unloading-building-materials', alt3='Forklift unloading building materials from a truck', short='Rough Terrain Forklift Hire',
    title='Rough Terrain Forklift Hire Melbourne | 2 to 10 Tonne | Forge Lift Forklifts',
    desc='Rough terrain forklift hire in Melbourne for building sites, farms and unsealed yards. 2 to 10 tonne capacity, diesel or LPG, delivered across Victoria.',
    h1='Rough Terrain Forklift Hire Melbourne', service_type='Rough terrain forklift hire', quote_service='Rough terrain forklift hire',
    intro='Rough terrain forklift hire in Melbourne for building sites, farms and unsealed yards. Our rough terrain forklifts lift 2 to 10 tonnes to around 6 metres, on pneumatic tyres with high ground clearance. Diesel and LPG options, delivered across Melbourne and regional Victoria.',
    cta='Get a Rough Terrain Quote', ticks=['2 to 10 tonne', 'Diesel or LPG', 'Melbourne & regional VIC'],
    alt1='Rough terrain forklift hire Melbourne – rough terrain forklift on a construction site', img2_desc='diesel-forklift-on-site',
    alt2='Diesel forklift lifting materials on an outdoor industrial site',
    sections=[
        dict(h2='Made for ground a standard forklift cannot handle', img=True, html='''<p>Standard forklifts are built for concrete. On gravel, mud or grass they lose grip and can tip. Rough terrain forklifts are built for it.</p>
        <ul class="lp-list"><li>Large pneumatic tyres for grip on loose and soft ground.</li><li>High ground clearance over ruts, kerbs and debris.</li><li>Diesel or LPG power for long outdoor shifts.</li><li>Capacity from 2 to 10 tonnes for heavy building materials.</li></ul>'''),
        dict(h2='Rough terrain forklift specs', html='''<table class="spec-table"><tr><th>Capacity</th><td>2 – 10 tonne</td></tr><tr><th>Lift height</th><td>Up to 6 m</td></tr><tr><th>Power</th><td>Diesel or LPG</td></tr><tr><th>Ground</th><td>Unsealed, uneven and soft surfaces</td></tr><tr><th>Hire terms</th><td>Daily, weekly, monthly or long term</td></tr><tr><th>Delivery</th><td>Metro Melbourne and regional Victoria</td></tr></table>'''),
        dict(h2='Common rough terrain jobs', img=True, flip=True, html='''<ul class="lp-list"><li>Unloading bricks, pavers, steel and timber on building sites.</li><li>Moving pallets around farms, orchards and wineries.</li><li>Landscape supply yards and nurseries.</li><li>Civil and infrastructure sites.</li><li>Events and outdoor installs on grass.</li></ul>'''),
        dict(h2='Tell us about your site', html='''<p>The right machine depends on your ground, access and loads. When you ask for a quote, include:</p>
        <ul class="lp-list"><li>The heaviest load and how high it needs to go.</li><li>Ground conditions: gravel, mud, grass or slope.</li><li>Gate width and any access limits for delivery.</li></ul>'''),
    ],
    steps=['Send your load, lift height, ground conditions and site address.', 'We match the right capacity and send a clear price.', 'Delivered to your site, with 24/7 breakdown support during the hire.'],
    step3_h='Delivered to site',
    faq_h2='Rough terrain forklift hire FAQs',
    faqs=[('What is a rough terrain forklift?', 'A forklift built for outdoor, uneven ground. It has large pneumatic tyres, high ground clearance and usually a diesel or LPG engine.'),
          ('Diesel or LPG: which should I hire?', 'Diesel suits heavy, all-day outdoor work. LPG suits mixed sites where the machine also works under cover. Tell us how you will use it and we will advise.'),
          ('Do you deliver to regional Victoria?', 'Yes. We deliver across metro Melbourne and regional Victoria. Regional deliveries are scheduled with you.'),
          ('Do operators need a licence?', 'Yes. Operating a forklift in Victoria requires a current high risk work licence (LF class).')],
    related=['short-term-forklift-hire-melbourne', 'electric-forklift-hire-melbourne', 'forklift-servicing-melbourne'],
    cta_h2='Need a rough terrain forklift on site?', cta_p='Tell us about your ground and loads. We reply within the hour.'))

LP.append(dict(
    slug='short-term-forklift-hire-melbourne', img3_desc='diesel-forklift-for-daily-hire', alt3='Diesel forklift available for daily hire', short='Short Term Forklift Hire',
    title='Short Term Forklift Hire Melbourne | Daily & Weekly | Forge Lift Forklifts',
    desc='Short term forklift hire in Melbourne by the day or week. Electric, LPG, diesel, reach and rough terrain forklifts with same-day delivery and 24/7 support.',
    h1='Short Term Forklift Hire Melbourne', service_type='Short term forklift hire', quote_service='Short term forklift hire',
    intro='Short term forklift hire in Melbourne, from a single day to a few weeks. Call before noon and a certified machine can be on your metro site the same day. Electric, LPG, diesel, reach and rough terrain forklifts are all available for short hire.',
    cta='Get a Short Term Hire Quote', ticks=['From one day', 'Same-day metro delivery', 'All machine types'],
    alt1='Short term forklift hire Melbourne – forklift unloading a delivery truck', img2_desc='lpg-forklift-for-short-term-hire',
    alt2='LPG forklift available for daily or weekly hire',
    sections=[
        dict(h2='Hire for a day, a week or a month', img=True, html='''<p>Short term hire covers the jobs that do not justify owning a machine.</p>
        <ul class="lp-list"><li>Container and stock deliveries.</li><li>Seasonal peaks such as the lead-up to Christmas.</li><li>Covering a forklift that has broken down.</li><li>Site moves, shutdowns and stocktakes.</li><li>One-off projects and events.</li></ul>'''),
        dict(h2='What every short term hire includes', html='''<ul class="lp-list"><li>Delivery to your site and pick-up at the end.</li><li>A serviced, safety-inspected machine.</li><li>24/7 breakdown support for the whole hire.</li><li>A clear price before you book.</li></ul>'''),
        dict(h2='Machines available for short hire', img=True, flip=True, html='''<table class="spec-table"><tr><th>Electric forklifts</th><td>1 – 5 t, indoor</td></tr><tr><th>LPG forklifts</th><td>1.5 – 7 t, indoor and outdoor</td></tr><tr><th>Diesel forklifts</th><td>2 – 25 t, heavy outdoor</td></tr><tr><th>Reach trucks</th><td>1 – 2.5 t, up to 12 m</td></tr><tr><th>Rough terrain</th><td>2 – 10 t, unsealed ground</td></tr></table>
        <p>See <a href="/services/electric-forklift-hire-melbourne">electric forklift hire</a> or <a href="/services/rough-terrain-forklift-hire-melbourne">rough terrain forklift hire</a> for details.</p>'''),
    ],
    steps=['Tell us the load, site and dates you need the forklift.', 'We send a clear price for the hire period.', 'Book before noon and it can be on your metro site today.'],
    faq_h2='Short term forklift hire FAQs',
    faqs=[('What is the minimum hire period?', 'You can hire a forklift for a single day.'),
          ('Can I extend my hire?', 'Yes. Talk to us before your end date and we will work out an extension.'),
          ('How fast can you deliver?', 'Book before noon and we can deliver to most metro Melbourne sites the same day.'),
          ('What if the forklift breaks down during the hire?', 'Call our 24/7 line. A mobile technician will repair it on site or we will arrange a replacement.')],
    related=['electric-forklift-hire-melbourne', 'rough-terrain-forklift-hire-melbourne', 'reach-truck-hire-melbourne'],
    cta_h2='Need a forklift for a few days?', cta_p='Same-day delivery across metro Melbourne when you book before noon.'))

LP.append(dict(
    slug='sell-my-forklift-melbourne', img3_desc='forklift-assessed-for-sale', alt3='Yellow forklift being assessed for sale', short='Sell Your Forklift',
    title='Sell My Forklift Melbourne | Free On-Site Valuation | Forge Lift Forklifts',
    desc='Sell your forklift in Melbourne with a free on-site valuation. We buy any make and age, settle fast and collect from your site across Melbourne and Victoria.',
    h1='Sell Your Forklift in Melbourne', service_type='Used forklift buying', quote_service='Sell My Forklift',
    intro='Sell your forklift in Melbourne without the hassle of a private sale. We buy forklifts of any make and age, with a free on-site valuation and fast settlement. Once we agree a price, we collect the machine from your site.',
    cta='Get a Free Valuation', ticks=['Any make or age', 'Free on-site valuation', 'We collect'],
    alt1='Sell my forklift Melbourne – used forklift ready for valuation', img2_desc='used-forklift-collection',
    alt2='Used diesel forklift being assessed before collection',
    sections=[
        dict(h2='We buy any make and age', img=True, html='''<p>Running, tired or off the road, we will look at it. That includes counterbalance forklifts, reach trucks, and electric, LPG and diesel machines.</p>
        <ul class="lp-list"><li>Single machines or several units.</li><li>Toyota, Crown, Linde, Hyster, Yale, Mitsubishi, Jungheinrich, Komatsu and more.</li><li>Machines with or without service history.</li></ul>'''),
        dict(h2='How selling your forklift works', html='''<ul class="lp-list"><li><strong>Send details.</strong> Make, model, hours and a few photos.</li><li><strong>Free on-site valuation.</strong> We inspect the forklift at your site.</li><li><strong>Get an offer.</strong> A clear price with no obligation.</li><li><strong>Fast settlement.</strong> We pay and collect from your site.</li></ul>'''),
        dict(h2='What affects the price', img=True, flip=True, html='''<ul class="lp-list"><li>Age and operating hours.</li><li>Battery condition on electric machines.</li><li>Mast, tyres and hydraulics.</li><li>Service history and compliance records.</li><li>Attachments such as side shifts and fork positioners.</li></ul>'''),
        dict(h2='Replacing the machine?', html='''<p>If you are selling because you need something different, we can quote a new or used forklift, or <a href="/services/short-term-forklift-hire-melbourne">hire</a>, at the same visit.</p>'''),
    ],
    steps=['Send the make, model, hours and a few photos.', 'We inspect on site and make a clear offer.', 'We pay and collect the forklift from your site.'],
    step3_h='Paid & collected',
    faq_h2='Selling your forklift: FAQs',
    faqs=[('Do you buy forklifts that do not run?', 'Yes. Send us the details and photos and we will tell you what we can offer.'),
          ('Is the valuation free?', 'Yes. The on-site valuation is free and there is no obligation to sell.'),
          ('Do you collect the forklift?', 'Yes. Once we agree a price, we collect the forklift from your site.'),
          ('Can I sell my forklift and hire one instead?', 'Yes. We can arrange a hire machine at the same time.')],
    related=['short-term-forklift-hire-melbourne', 'forklift-servicing-melbourne', 'electric-forklift-hire-melbourne'],
    cta_h2='Ready to sell your forklift?', cta_p='Send the make, model and hours. We reply within the hour.'))

LP.append(dict(
    slug='forklift-servicing-melbourne', img3_desc='reach-truck-maintenance', alt3='Reach truck back in service after maintenance', short='Forklift Servicing',
    title='Forklift Servicing Melbourne | On-Site & 24/7 | Forge Lift Forklifts',
    desc='Forklift servicing in Melbourne for all major makes. Scheduled maintenance, safety inspections and 24/7 breakdown repairs from mobile technicians on site.',
    h1='Forklift Servicing Melbourne', service_type='Forklift servicing and repairs', quote_service='Forklift servicing',
    intro='Forklift servicing in Melbourne for all major makes, carried out on your site by our mobile workshop technicians. We handle scheduled maintenance, safety inspections and breakdown repairs, with a 24/7 line for when a machine stops mid-shift.',
    cta='Book a Service', ticks=['All major makes', 'Serviced on your site', '24/7 breakdown line'],
    alt1='Forklift servicing Melbourne – technician servicing a forklift on site', img2_desc='serviced-electric-forklift',
    alt2='Electric forklift back at work after a scheduled service',
    sections=[
        dict(h2='Scheduled servicing that fits your shifts', img=True, html='''<p>Regular servicing keeps forklifts safe and stops small faults turning into breakdowns.</p>
        <ul class="lp-list"><li>Service intervals set to your make, model and hours.</li><li>Work done on site, around your shifts.</li><li>A written report after every service.</li></ul>'''),
        dict(h2='Safety inspections', html='''<p>Forklifts need regular checks to keep your site compliant. Our technicians inspect brakes, steering, mast, chains, forks, tyres, lights and alarms, then tell you what needs attention.</p>'''),
        dict(h2='24/7 breakdown repairs', img=True, flip=True, html='''<p>When a forklift stops mid-shift, call our 24/7 line. Mobile technicians carry common parts and repair most faults on site.</p>
        <p>If a repair will take longer, ask about a <a href="/services/short-term-forklift-hire-melbourne">short term hire forklift</a> to keep you running.</p>'''),
        dict(h2='Makes we service', html='''<ul class="lp-list"><li>Toyota, Crown, Linde, Hyster and Yale</li><li>Mitsubishi, Jungheinrich and Komatsu</li><li>Electric, LPG and diesel forklifts, reach trucks and rough terrain machines</li></ul>'''),
    ],
    steps=['Tell us the make, model, hours and what is wrong.', 'We confirm a time and send a clear price.', 'A mobile technician services or repairs it on your site.'],
    step3_h='Fixed on site',
    faq_h2='Forklift servicing FAQs',
    faqs=[('How often should a forklift be serviced?', 'Most manufacturers set service intervals by operating hours. We follow the schedule for your make and model and remind you when the next one is due.'),
          ('Do you service forklifts on site?', 'Yes. Our mobile workshop technicians service and repair forklifts at your site across Melbourne and regional Victoria.'),
          ('Do you service all brands?', 'We service all major makes, including Toyota, Crown, Linde, Hyster, Yale, Mitsubishi, Jungheinrich and Komatsu.'),
          ('Can you come out after hours?', 'Yes. Our breakdown line runs 24/7.')],
    related=['short-term-forklift-hire-melbourne', 'sell-my-forklift-melbourne', 'electric-forklift-hire-melbourne'],
    cta_h2='Forklift due for a service?', cta_p='Book a technician to your site. We reply within the hour.'))

for p in LP:
    SERVICES[p['slug']] = p['short']

# ---------------------------------------------------------------- other pages
def page_home():
    body = fill(open(os.path.join(ROOT, 'scripts/content/home.html')).read())
    p = dict(path='/', title='Forklift Hire Melbourne | Same-Day Delivery | Forge Lift Forklifts',
             desc='Forklift hire in Melbourne with same-day metro delivery. Electric, LPG, diesel, reach and rough terrain forklifts, plus sales, buy-backs and 24/7 servicing.',
             preload_img=('/img/forklift-hire-melbourne-960.webp', '/img/forklift-hire-melbourne-640.webp 640w, /img/forklift-hire-melbourne-960.webp 960w'),
             jsonld=[ORG, {'@context': 'https://schema.org', '@type': 'WebSite', 'name': BRAND, 'url': SITE + '/'}])
    return p, head(p) + nav(home=True) + '\n  <main>\n' + body + '\n  </main>' + footer()

def page_hub():
    items = [('Home', '/'), ('Services', '/services')]
    groups = [('Forklift hire', 'Delivered across Melbourne, same day when you book before noon.',
               ['electric-forklift-hire-melbourne', 'short-term-forklift-hire-melbourne', 'reach-truck-hire-melbourne', 'rough-terrain-forklift-hire-melbourne']),
              ('Sell & service', 'Keep your own fleet running, or turn a spare machine into cash.',
               ['forklift-servicing-melbourne', 'sell-my-forklift-melbourne'])]
    names = {p['slug']: p['h1'] for p in LP}
    cards = ''.join(f'''<div class="hub-card"><h2>{esc(g)}</h2><p>{esc(d)}</p><ul>{''.join(f'<li><a href="/services/{s}">{esc(names[s])}</a></li>' for s in sl)}</ul></div>''' for g, d, sl in groups)
    body = f'''
  <main>
  <section class="page-hero"><div class="container" style="padding-top:64px;padding-bottom:64px">
    {crumbs_html(items)}
    <h1 style="font-family:var(--display);font-weight:900;font-size:clamp(48px,6vw,84px);line-height:.94;text-transform:uppercase;margin-bottom:18px">Services</h1>
    <p class="lead">Forge Lift has supplied, serviced and bought forklifts across Melbourne since 2009. Here are the most common ways customers use us:</p>
  </div></section>
  <section class="lp"><div class="container">
    <div class="hub-grid">{cards}</div>
    <div class="hub-tag">
      <h2>One call. The right machine.</h2>
      <p>Local, independent and on call 24/7 across Melbourne and regional Victoria.</p>
      <div class="hero-btns" style="justify-content:center"><a href="/quote" class="btn btn-primary btn-lg">Get a Free Quote {ARROW}</a><a href="tel:{PHONE_TEL}" class="btn btn-outline-dark btn-lg">Call {PHONE}</a></div>
    </div>
  </div></section>
  </main>'''
    p = dict(path='/services', title='Forklift Services Melbourne | Hire, Sell & Servicing | Forge Lift Forklifts',
             desc='Forklift services in Melbourne: electric, reach truck, rough terrain and short term forklift hire, forklift servicing and forklift buying across Victoria.',
             jsonld=[ORG, crumbs_ld(items)])
    return p, head(p) + nav() + body + footer()

def page_quote():
    items = [('Home', '/'), ('Get a quote', '/quote')]
    body = f'''
  <main>
  <div class="container quote-wrap">
    <div class="quote-side">
      {crumbs_html(items)}
      <h1>Get a Forklift Quote</h1>
      <p>Tell us what you need and we will reply within the hour during business hours. For breakdowns or same-day hire, call us direct. We answer 24/7.</p>
      {big_call()}
      <ul class="ticks" style="flex-direction:column"><li>Same-day metro delivery when you book before noon</li><li>Certified, safety-inspected machines</li><li>No obligation</li></ul>
    </div>
    {quote_form('h2')}
  </div>
  </main>'''
    p = dict(path='/quote', title='Get a Forklift Quote | Reply Within the Hour | Forge Lift Forklifts',
             desc='Get a forklift quote from Forge Lift for hire, purchase, servicing or selling your forklift. We reply within the hour. Same-day delivery across Melbourne.',
             jsonld=[ORG, crumbs_ld(items)])
    return p, head(p) + nav() + body + footer()

def page_legal(kind):
    if kind == 'privacy':
        title, h1, path = 'Privacy Policy | Forge Lift Forklifts', 'Privacy Policy', '/privacy'
        desc = 'How Forge Lift Forklifts collects, uses and protects the personal information you give us when you request a quote, call or email us about forklifts.'
        content = f'''<p class="muted">Last updated {TODAY}</p>
      <p>Forge Lift Forklifts Pty Ltd ("we", "us") respects your privacy. This policy explains what personal information we collect and how we use it, in line with the Australian Privacy Principles.</p>
      <h2>What we collect</h2><ul><li>Details you give us in a quote form, by phone or by email, such as your name, company, phone number, email address, site location and job details.</li><li>Basic technical information your browser sends when you visit the site, such as pages viewed and device type.</li></ul>
      <h2>How we use it</h2><ul><li>To respond to your enquiry and prepare quotes.</li><li>To deliver, service, buy or hire forklifts for you.</li><li>To keep records required by law.</li></ul><p>We do not sell your personal information.</p>
      <h2>Who we share it with</h2><p>We share information only with service providers who help us run our business, such as our form-handling and email providers, and only for the purposes above. Website enquiries are stored securely with our hosting provider (Vercel) and delivered to our team by our email provider (Resend).</p>
      <h2>Storage and security</h2><p>We take reasonable steps to protect your information from misuse, loss and unauthorised access.</p>
      <h2>Access and correction</h2><p>You can ask to see or correct the personal information we hold about you by emailing <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
      <h2>Complaints</h2><p>If you have a concern about how we handle your information, email us first. If you are not satisfied, you can contact the Office of the Australian Information Commissioner (oaic.gov.au).</p>'''
    else:
        title, h1, path = 'Terms of Use | Forge Lift Forklifts', 'Terms of Use', '/terms'
        desc = 'Terms of use for the Forge Lift Forklifts website. Hire, purchase and servicing are covered by the written agreement you receive with your quote.'
        content = f'''<p class="muted">Last updated {TODAY}</p>
      <p>These terms apply to your use of forgelifts.com.au. By using the site you agree to them.</p>
      <h2>Information on this site</h2><p>We aim to keep specifications, capacities and service details accurate, but they are a general guide. Confirm details for your job with us before you rely on them.</p>
      <h2>Quotes and agreements</h2><p>Website enquiries are not a binding offer. Forklift hire, sales, purchases and servicing are covered by the written quote and agreement we provide for each job.</p>
      <h2>Intellectual property</h2><p>The content, logo and design of this site belong to Forge Lift Forklifts Pty Ltd. Do not copy or reuse them without permission.</p>
      <h2>Links</h2><p>Links to other websites are provided for convenience. We are not responsible for their content.</p>
      <h2>Liability</h2><p>To the extent permitted by law, including the Australian Consumer Law, we are not liable for loss arising from your use of this website.</p>
      <h2>Contact</h2><p>Questions about these terms: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>'''
    items = [('Home', '/'), (h1, path)]
    body = f'\n  <main><div class="container prose">{crumbs_html(items)}<h1>{h1}</h1>{content}</div></main>'
    p = dict(path=path, title=title, desc=desc, jsonld=[crumbs_ld(items)])
    return p, head(p) + nav() + body + footer()

def page_404():
    body = f'''
  <main><div class="container prose" style="text-align:center;max-width:none">
    <h1>Page not found</h1>
    <p>That page has moved or does not exist. Try one of these instead:</p>
    <div class="related" style="max-width:900px;margin:28px auto 0;text-align:left"><a href="/">Home</a><a href="/services">All services</a><a href="/quote">Get a quote</a></div>
  </div></main>'''
    p = dict(path='/404', title='Page Not Found | Forge Lift Forklifts', noindex=True,
             desc='The page you were looking for could not be found. Browse Forge Lift forklift hire, sales and servicing in Melbourne, or request a free quote.')
    return p, head(p) + nav() + body + footer()

# ---------------------------------------------------------------- write
def write(rel, content):
    full = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w') as f:
        f.write(content)

def main():
    out = []
    p, h = page_home(); write('index.html', h); out.append((p, 1.0))
    p, h = page_hub(); write('services/index.html', h); out.append((p, 0.9))
    for lp in LP:
        p, h = landing(lp); write(f"services/{lp['slug']}.html", h); out.append((p, 0.9))
    p, h = page_quote(); write('quote.html', h); out.append((p, 0.6))
    for k in ('privacy', 'terms'):
        p, h = page_legal(k); write(f'{k}.html', h); out.append((p, 0.2))
    p, h = page_404(); write('404.html', h)
    # sitemap: built pages + blog posts
    urls = [(p['path'], pr) for p, pr in out if not p.get('noindex')]
    urls += [('/blog/forklift-hire-cost-australia', 0.5), ('/blog/how-to-choose-a-forklift', 0.5)]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>\n' for u, pr in urls)
    sm += '</urlset>\n'
    write('sitemap.xml', sm)
    write('robots.txt', f'User-agent: *\nAllow: /\nDisallow: /scripts/\n\nSitemap: {SITE}/sitemap.xml\n')
    for p, _ in out:
        print(f"{p['path']:50} title {len(p['title']):3}  desc {len(p['desc'])}")

if __name__ == '__main__':
    main()
