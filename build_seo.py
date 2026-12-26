#!/usr/bin/env python3
"""Cool Parts SEO + analytics builder. Run from the root of the cool-parts repo.

  python3 build_seo.py https://coolparts.sa                 (no analytics)
  python3 build_seo.py https://coolparts.sa G-XXXXXXXXXX    (with GA4)

It tags index.html and products/*.html, writes a separate Arabic copy of every
page under /ar/, and writes sitemap.xml and robots.txt. Safe to run again:
edit the English files, re-run, commit. Never edit /ar/ by hand.
"""
import glob, html, json, os, re, sys

if len(sys.argv) < 2 or not sys.argv[1].startswith("https://"):
    sys.exit(__doc__)
BASE = sys.argv[1].rstrip("/")
GA = sys.argv[2] if len(sys.argv) > 2 else ""
if GA and not re.fullmatch(r"G-[A-Z0-9]+", GA):
    sys.exit("The analytics ID must look like G-ABC123XYZ")
if not os.path.exists("index.html") or not os.path.isdir("products"):
    sys.exit("Run this from the root of the cool-parts repo.")
PHONE = "+966597890155"

# slug: (English search phrase, Arabic search phrase). Edit freely, then re-run.
T = {
 "compressors": ("AC Compressors", "كمبروسر مكيف وضواغط تبريد"),
 "filter-dryers": ("Filter Dryers", "فلتر دراير للتكييف والتبريد"),
 "thermostats": ("AC Thermostats", "ثرموستات مكيف وثلاجة"),
 "ac-valves": ("AC Valves", "بلوف وصمامات مكيفات"),
 "capacitors": ("AC Capacitors", "كباستر مكيف (مكثفات)"),
 "contactors": ("AC Contactors", "كونتاكتور مكيف"),
 "motors": ("AC Fan Motors", "مواتير مكيفات"),
 "evp-motors": ("Evaporator Motors", "مواتير مبخرات تبريد"),
 "fans-and-blades": ("AC Fans and Blades", "مراوح وريش مكيفات"),
 "remote-kits": ("AC Remote and Control Kits", "كروت وأطقم ريموت مكيفات"),
 "timers": ("Defrost Timers", "تايمر ثلاجة وتبريد"),
 "copper-fittings": ("Copper Fittings", "وصلات وأكواع نحاس"),
 "copper-brass": ("Copper and Brass Fittings", "صواميل ووصلات نحاس للتكييف"),
 "refrigerant-freons": ("Refrigerant Gas", "فريون مكيفات وغازات تبريد"),
 "oils-cleaners": ("Compressor Oils and Coil Cleaners", "زيت كمبروسر ومنظف مكيفات"),
 "heating-elements": ("Heating Elements", "هيتر وعناصر تسخين"),
 "manifold-tools": ("Manifold Gauges and HVAC Tools", "ساعات فريون وعدة تكييف"),
 "welding-tools": ("Brazing and Welding Tools", "عدة لحام نحاس"),
 "thermometers": ("Refrigeration Thermometers", "ميزان حرارة للتبريد"),
 "ac-brackets": ("AC Wall Brackets", "حوامل مكيفات سبليت"),
 "wm-gears": ("Washing Machine Gears", "جير غسالات"),
 "wm-spares": ("Washing Machine Spare Parts", "قطع غيار غسالات"),
 "vc-spares": ("Vacuum Cleaner Spare Parts", "قطع غيار مكانس كهربائية"),
 "desert-cooler": ("Desert Cooler Parts", "قطع غيار مكيف صحراوي"),
 "cold-storage": ("Cold Room Parts", "قطع غيار غرف تبريد"),
 "ac-remotes": ("AC Remotes", "ريموت مكيف"),
 "copper-pipes": ("AC Copper Pipes", "مواسير نحاس للمكيفات"),
 "insulation-rubbers": ("AC Pipe Insulation", "عازل مواسير مكيفات"),
}
START, END = "<!-- SEO:START -->", "<!-- SEO:END -->"


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def write(p, s):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


# Addresses leave out ".html": Cloudflare Pages redirects to that form and GitHub Pages serves it too.
def url(slug, lang):
    return BASE + ("/ar" if lang == "ar" else "") + (f"/products/{slug}" if slug else "/")


def meta(slug, lang, src):
    if not slug:
        return (("HVAC Spare Parts in Riyadh, Saudi Arabia | Cool Parts",
                 "Wholesale and retail AC, refrigeration and washing machine spare parts in Riyadh. "
                 "28 categories, no minimum order. Send your parts list on WhatsApp for a quote.")
                if lang == "en" else
                ("قطع غيار مكيفات وتبريد في الرياض | كول بارتس",
                 "قطع غيار مكيفات وتبريد وغسالات بالجملة والتجزئة في الرياض. 28 فئة وبدون حد أدنى للطلب. "
                 "أرسل قائمة القطع عبر واتساب واحصل على السعر."))
    en, ar = T.get(slug, (slug.replace("-", " ").title(),) * 2)
    m = re.search(r'class="subtitle">\s*<span class="en">(.*?)</span>\s*<span class="ar">(.*?)</span>', src, re.S)
    sub = html.unescape(m.group(1 if lang == "en" else 2).strip()) if m else ""
    if lang == "en":
        return (f"{en} in Riyadh, Saudi Arabia | Cool Parts",
                f"{sub}. Wholesale and retail from one piece, delivered across Saudi Arabia. Get prices on WhatsApp.")
    return (f"{ar} في الرياض | كول بارتس",
            f"{sub}. جملة وتجزئة من قطعة واحدة مع التوصيل داخل السعودية. اطلب السعر عبر واتساب.")


def block(slug, lang, title, desc, img):
    e = lambda s: html.escape(s, quote=True)
    brand = "Cool Parts" if lang == "en" else "كول بارتس"
    if slug:
        name = T.get(slug, (slug, slug))[0 if lang == "en" else 1]
        data = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": name,
                 "url": url(slug, lang), "description": desc, "inLanguage": lang},
                {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": brand, "item": url("", lang)},
                    {"@type": "ListItem", "position": 2, "name": name, "item": url(slug, lang)}]}]
    else:
        data = [{"@context": "https://schema.org", "@type": "OnlineStore", "@id": BASE + "/#store",
                 "name": "Cool Parts", "alternateName": "كول بارتس", "url": BASE + "/",
                 "description": desc, "telephone": PHONE,
                 "address": {"@type": "PostalAddress", "addressLocality": "Riyadh", "addressCountry": "SA"},
                 "areaServed": {"@type": "Country", "name": "Saudi Arabia"},
                 "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "telephone": PHONE,
                                  "url": "https://wa.me/966597890155", "availableLanguage": ["ar", "en"]}},
                {"@context": "https://schema.org", "@type": "WebSite", "name": "Cool Parts", "url": BASE + "/"}]
    out = [START,
           f'<link rel="canonical" href="{url(slug, lang)}">',
           f'<link rel="alternate" hreflang="en" href="{url(slug, "en")}">',
           f'<link rel="alternate" hreflang="ar" href="{url(slug, "ar")}">',
           f'<link rel="alternate" hreflang="x-default" href="{url(slug, "en")}">',
           f'<meta property="og:title" content="{e(title)}">',
           f'<meta property="og:description" content="{e(desc)}">',
           '<meta property="og:type" content="website">',
           f'<meta property="og:site_name" content="{brand}">',
           f'<meta property="og:url" content="{url(slug, lang)}">',
           f'<meta property="og:image" content="{BASE}/{img}">',
           f'<meta property="og:locale" content="{"en_US" if lang == "en" else "ar_SA"}">',
           '<meta name="twitter:card" content="summary_large_image">']
    out += ['<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
            + "</script>" for d in data]
    if GA:
        out.append(f"""<script async src="https://www.googletagmanager.com/gtag/js?id={GA}"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){{dataLayer.push(arguments);}}
gtag('js', new Date());
gtag('config', '{GA}');
document.addEventListener('click', function (e) {{
  var a = e.target.closest && e.target.closest('a[href*="wa.me/"]');
  if (a) gtag('event', 'whatsapp_click', {{ page_lang: document.documentElement.lang, category: '{slug or "home"}' }});
}});
</script>""")
    return "\n".join(out + [END])


def head(src, slug, lang, title, desc, img):
    src = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", src, flags=re.S)
    src = re.sub(r'<meta property="og:[^>]*>\n?', "", src)
    src = re.sub(r"<title>.*?</title>", lambda m: f"<title>{html.escape(title)}</title>", src, count=1, flags=re.S)
    src = re.sub(r'<meta name="description"[^>]*>',
                 lambda m: f'<meta name="description" content="{html.escape(desc, quote=True)}">', src, count=1)
    return src.replace("</head>", block(slug, lang, title, desc, img) + "\n</head>", 1)


def drop_spans(src, cls):
    """Remove <span class="cls">...</span>, including nested spans."""
    tag = f'<span class="{cls}">'
    while (i := src.find(tag)) >= 0:
        depth = 0
        for m in re.finditer(r"<span\b|</span>", src[i:]):
            depth += 1 if m.group() != "</span>" else -1
            if depth == 0:
                src = src[:i] + src[i + m.end():]
                break
        else:
            sys.exit(f"Unclosed {tag}")
    return src


def swap(src, old, new, where):
    if old not in src and new not in src:
        print(f"  warning: '{old[:50]}' not found in {where}")
    return src.replace(old, new)


def grid(src, lang):
    """Plain links inside the category grid, so crawlers see them before JavaScript runs."""
    links = "".join(f'<a href="products/{s}.html">{html.escape(T[s][0 if lang == "en" else 1])}</a> '
                    for s in slugs if s in T)
    return re.sub(r'(<div class="cat-grid" id="cat-grid">).*?(</div>)', lambda m: m[1] + links + m[2],
                  src, count=1, flags=re.S)


slugs = sorted(os.path.basename(p)[:-5] for p in glob.glob("products/*.html"))
for s in slugs:
    if s not in T:
        print(f"  warning: no search phrases for {s}; add it to T")

# Home
src = read("index.html")
src = swap(src, "onclick=\"setLang('ar')\"", "onclick=\"location.href='ar/'\"", "index.html")
t, d = meta("", "en", src)
en = grid(head(src, "", "en", t, d, "images/compressors.jpg"), "en")
write("index.html", en)
t, d = meta("", "ar", src)
ar = grid(head(src, "", "ar", t, d, "images/compressors.jpg"), "ar")
ar = drop_spans(ar, "en").replace('<html lang="en">', '<html lang="ar" dir="rtl">')
ar = ar.replace('data-lang="en" dir="ltr"', 'data-lang="ar" dir="rtl"')
ar = ar.replace('src="images/', 'src="../images/').replace("img:'images/", "img:'../images/")
ar = ar.replace("onclick=\"location.href='ar/'\"", "").replace("onclick=\"setLang('en')\"", "onclick=\"location.href='../'\"")
ar = ar.replace("\nrenderCats();\n", "\nsetLang('ar');\n")
write("ar/index.html", ar)

# Categories
for s in slugs:
    p = f"products/{s}.html"
    src = swap(read(p), 'onclick="toggleLang()"', f"onclick=\"location.href='../ar/products/{s}.html'\"", p)
    m = re.search(r'<img src="\.\./(images/[^"]+)"', src)
    img = m.group(1) if m else "images/compressors.jpg"
    t, d = meta(s, "en", src)
    write(p, head(src, s, "en", t, d, img))
    t, d = meta(s, "ar", src)
    ar = drop_spans(head(src, s, "ar", t, d, img).replace(
        '<span class="en">العربية</span>', "").replace('<span class="ar">English</span>', "English"), "en")
    ar = ar.replace('<html lang="en">', '<html lang="ar" dir="rtl">').replace('id="app" data-lang="en"', 'id="app" data-lang="ar" dir="rtl"')
    ar = ar.replace('src="../images/', 'src="../../images/')
    ar = ar.replace(f"location.href='../ar/products/{s}.html'", f"location.href='../../products/{s}.html'")
    write("ar/" + p, ar)

# Sitemap + robots
rows = []
for s in [""] + slugs:
    alt = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url(s, l)}"/>' for l in ("en", "ar"))
    rows += [f"<url><loc>{url(s, l)}</loc>{alt}</url>" for l in ("en", "ar")]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
      'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + "\n</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
print(f"Done: {len(slugs) + 1} English pages tagged, {len(slugs) + 1} Arabic pages written, sitemap.xml and robots.txt written.")
if not GA:
    print("Analytics not added (no G- ID given).")