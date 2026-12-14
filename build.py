#!/usr/bin/env python3
"""Bygger docksidedowntown.se från data/site.json. Inga beroenden – bara Python 3.

  python3 build.py            -> skriver sajten (för publicering)
  python3 build.py --preview  -> samma, men länkar pekar på index.html (för förhandsvisning)
"""
import json, sys, html, os, datetime

PREVIEW = "--preview" in sys.argv
SEARCHMETA = '<meta name="claude:search" content="Testversion av hemsidan för Dockside Downtown, en kvarterskrog, grillrestaurang och bar i Karlshamn. Visar meny med priser, grillrätter, dryckeslista, aktuellt, öppettider och hitta hit, på svenska och engelska. Mörk varm färgsättning med restaurangens egna bilder.">\n'
_raw = open(os.path.join(os.path.dirname(__file__) or ".", "data/site.json"), encoding="utf-8").read()
D = json.loads(_raw.replace("{drink}", json.loads(_raw).get("drink_price", "179")))
SITE = D["site"]
TODAY = datetime.date.today().isoformat()
e = lambda s: html.escape(str(s), quote=True)

PAGES = {  # key: (lang, path)
    "home_sv": ("sv", ""), "drinks_sv": ("sv", "dryck/"),
    "home_en": ("en", "en/"), "drinks_en": ("en", "en/drinks/"),
}
ALT = {"home_sv": "home_en", "home_en": "home_sv", "drinks_sv": "drinks_en", "drinks_en": "drinks_sv"}

T = {
 "sv": dict(menu="Meny", order="Beställ", find="Hitta hit", drinks="Bar & dryck", lang="English", call="Ring",
   kicker="Bar · Pizza · Grill · Kungsgatan 22, Karlshamn",
   lead="Kvarterskrogen på Kungsgatan. Napolitansk pizza från het ugn, grill, kall öl och goda drinkar – ät här eller ring och hämta.",
   take="Beställ avhämtning", seemenu="Se menyn", menu_h="Menyn", prices="Alla priser i kronor",
   allergy="Fråga personalen om allergier och ursprung – vi hjälper gärna till.",
   news_h="Aktuellt", bar_h="Baren", bar_lead="Fyra sorters fatöl, husets viner och bubbel och några riktigt goda drinkar. Slå dig ner i baren eller loungen.",
   bar_cta="Se hela dryckeslistan", visit_h="Kom förbi", addr="Adress", takeaway="Avhämtning", booking="Bordsbokning",
   booking_t="Vi tar inte bokningar – kom in, det brukar lösa sig.", delivery="Hemleverans", delivery_t="Beställ via Foodplanet.",
   outdoor="Uteservering", outdoor_t="På framsidan och på bakgården.", hours="Öppettider",
   hours_note="Avvikande tider kring helger syns på vår", gprofile="Google-profil",
   foot="drivs av", sister="Systerkrog till", sister_name="Dockside Vägga Mat & Brygga",
   cookies="Cookie-inställningar", drinks_h="Bar & dryck", drinks_lead="Fatöl, husets viner, bubbel, drinkar och alkoholfritt. Alla priser i kronor.",
   back="Till startsidan", suggest="Förslag", lounge="Baren och loungen", ck_text="Vi vill använda cookies från Google Analytics för att se hur många som besöker sidan. Vi använder det bara för vår egen besöksstatistik. Okej?",
   ck_yes="Godkänn", ck_no="Avböj", order_fp="Beställ hem via Foodplanet",
   title_home="Dockside Downtown Karlshamn – pizza, grill & bar på Kungsgatan",
   desc_home="Kvarterskrog, grill och bar på Kungsgatan 22 i Karlshamn. Napolitansk pizza, grillat, fatöl och drinkar. Ingen bordsbokning – kom förbi eller ring 0454-120 90 för avhämtning.",
   title_drinks="Bar & dryck – fatöl, vin och drinkar | Dockside Downtown Karlshamn",
   desc_drinks="Dryckeslista på Dockside Downtown, Kungsgatan 22 i Karlshamn: fyra fatöl, husets viner och bubbel, drinkar och alkoholfritt – med priser."),
 "en": dict(menu="Menu", order="Order", find="Find us", drinks="Bar & drinks", lang="Svenska", call="Call",
   kicker="Bar · Pizza · Grill · Kungsgatan 22, Karlshamn",
   lead="The neighbourhood local on Kungsgatan. Neapolitan pizza from a hot oven, grill, cold beer and good cocktails – eat in or call for takeaway.",
   take="Order takeaway", seemenu="See the menu", menu_h="The menu", prices="All prices in Swedish kronor (SEK)",
   allergy="Ask our staff about allergies and origin – we're happy to help.",
   news_h="What's on", bar_h="The bar", bar_lead="Four beers on tap, house wines and bubbles, and a few really good cocktails. Grab a seat at the bar or in the lounge.",
   bar_cta="See the full drinks list", visit_h="Come by", addr="Address", takeaway="Takeaway", booking="Reservations",
   booking_t="We don't take bookings – just walk in, there's usually room.", delivery="Delivery", delivery_t="Order via Foodplanet.",
   outdoor="Outdoor seating", outdoor_t="Out front and in the back courtyard.", hours="Opening hours",
   hours_note="Holiday hours are shown on our", gprofile="Google profile",
   foot="is run by", sister="Sister restaurant of", sister_name="Dockside Vägga Mat & Brygga",
   cookies="Cookie settings", drinks_h="Bar & drinks", drinks_lead="Draught beer, house wines, bubbles, cocktails and alcohol-free. All prices in SEK.",
   back="Back to start", suggest="Suggestion", lounge="The bar and lounge", ck_text="We'd like to use Google Analytics cookies to count visitors. We only use it for our own visitor statistics. Okay?",
   ck_yes="Accept", ck_no="Decline", order_fp="Order delivery via Foodplanet",
   title_home="Dockside Downtown Karlshamn – pizza, grill & bar on Kungsgatan",
   desc_home="Neighbourhood restaurant, grill and bar at Kungsgatan 22 in Karlshamn, Sweden. Neapolitan pizza, grilled food, draught beer and cocktails. No reservations – walk in or call +46 454 120 90 for takeaway.",
   title_drinks="Bar & drinks – beer, wine and cocktails | Dockside Downtown Karlshamn",
   desc_drinks="Drinks list at Dockside Downtown, Kungsgatan 22, Karlshamn: four draught beers, house wines and bubbles, cocktails and alcohol-free – with prices."),
}

HOURS_JS = """  var H=%s;
  try{var now=new Date(new Date().toLocaleString('en-US',{timeZone:'Europe/Stockholm'})),d=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'][now.getDay()],m=now.getHours()*60+now.getMinutes();
  var open=H.some(function(h){if(h[0]!==d)return false;var o=h[1].split(':'),c=h[2].split(':');return m>=o[0]*60+ +o[1]&&m<c[0]*60+ +c[1]-15});
  document.querySelectorAll('.fp-open').forEach(function(a){a.hidden=!open});document.querySelectorAll('.fp-closed').forEach(function(a){a.hidden=open});}catch(e){}
"""

def url(key):  # absolute URL for canonical/hreflang
    return SITE + "/" + PAGES[key][1]

def href(frm, to, anchor=""):  # relative link between pages
    depth = PAGES[frm][1].count("/")
    p = "../" * depth + PAGES[to][1]
    if PREVIEW: p += "index.html"
    elif p == "": p = "./"
    return p + anchor

def root(frm):
    return "../" * PAGES[frm][1].count("/")

def nm(x, lang):
    return x[lang] if isinstance(x, dict) else x

def jpeg_size(path):
    """Läser bredd/höjd ur en JPEG utan externa bibliotek."""
    try:
        with open(path, "rb") as f:
            f.read(2)
            while True:
                m = f.read(2)
                if len(m) < 2 or m[0] != 0xFF: return None
                ln = int.from_bytes(f.read(2), "big")
                if m[1] in (0xC0, 0xC1, 0xC2):
                    f.read(1); h = int.from_bytes(f.read(2), "big"); w = int.from_bytes(f.read(2), "big")
                    return w, h
                f.read(ln - 2)
    except OSError:
        return None

def pic(r, name, alt, sizes="(max-width:760px) 100vw, 45vw", cls="", eager=False, w=800, h=600):
    has16 = os.path.exists(f"img/{name}-1600.webp")
    ss = lambda ext: f"{r}img/{name}-800.{ext} 800w" + (f", {r}img/{name}-1600.{ext} 1600w" if has16 else "")
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    w, h = jpeg_size(f"img/{name}-800.jpg") or (w, h)
    return (f'<picture><source type="image/webp" srcset="{ss("webp")}" sizes="{sizes}">'
            f'<img class="{cls}" src="{r}img/{name}-800.jpg" srcset="{ss("jpg")}" sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}" {load}></picture>')

def hours_rows(lang):
    rows = "".join(f"{e(h[lang])} {h['open'][:2].lstrip('0')}–{h['close'][:2].lstrip('0')}<br>" for h in D["hours"])
    return rows + e(D["closed"][lang])

def items_html(items, lang, show_suggest=False):
    out = []
    for it in items:
        if it.get("hidden"): continue
        badge = f' <span class="sug">{T[lang]["suggest"]}</span>' if (it.get("draft_item") and show_suggest) else ""
        desc = it.get(lang, "")
        out.append(f'<li><div class="row"><span class="n">{e(nm(it["name"], lang))}{badge}</span><span class="p">{e(it["price"])}</span></div>'
                   + (f'<p class="d">{e(desc)}</p>' if desc else "")
                   + (f'<p class="sz">{e(it["sizes"][lang])}</p>' if it.get("sizes") and it["sizes"][lang] else "") + "</li>")
    return '<ul class="items">' + "".join(out) + "</ul>"

def schema_restaurant(lang, key):
    t = T[lang]
    days = {}
    spec = [{"@type": "OpeningHoursSpecification", "dayOfWeek": h["day"], "opens": h["open"], "closes": h["close"]} for h in D["hours"]]
    sections = []
    for s in D["menu"]:
        sections.append({"@type": "MenuSection", "name": s[lang]["title"], "hasMenuItem": [
            {"@type": "MenuItem", "name": nm(i["name"], lang), **({"description": i[lang]} if i.get(lang) else {}),
             "offers": {"@type": "Offer", "price": i["price"].split(" ")[0].lstrip("+"), "priceCurrency": "SEK"}} for i in s["items"]]})
    sections.append({"@type": "MenuSection", "name": D["grill"][lang]["title"], "hasMenuItem": [
        {"@type": "MenuItem", "name": nm(i["name"], lang), "description": i[lang],
         "offers": {"@type": "Offer", "price": i["price"].split(" ")[0], "priceCurrency": "SEK"}} for i in D["grill"]["items"]]})
    data = {"@context": "https://schema.org", "@type": ["Restaurant", "BarOrPub"], "@id": SITE + "/#restaurang",
        "name": D["name"], "slogan": D["slogan"], "url": url(key), "telephone": D["phone_schema"],
        "description": t["desc_home"], "inLanguage": lang,
        "image": [SITE + "/img/diavola-1600.jpg", SITE + "/img/bar-interior-1600.jpg", SITE + "/img/exterior-800.jpg"],
        "logo": SITE + "/img/logo.png",
        "servesCuisine": ["Napolitansk pizza", "Pizza", "Grill", "Hamburgare"] if lang == "sv" else ["Neapolitan pizza", "Pizza", "Grill", "Burgers"],
        "priceRange": "169–325 SEK", "currenciesAccepted": "SEK", "acceptsReservations": False,
        "address": {"@type": "PostalAddress", "streetAddress": D["street"], "postalCode": D["postal"], "addressLocality": D["city"], "addressRegion": D["region"], "addressCountry": "SE"},
        "hasMap": D["maps"], "openingHoursSpecification": spec,
        "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True} for n in (["Uteservering", "Avhämtning", "Glutenfri pizzabotten"] if lang == "sv" else ["Outdoor seating", "Takeaway", "Gluten-free pizza base"])],
        "parentOrganization": {"@type": "Organization", "name": D["company"]},
        "sameAs": [u for u in [D["instagram"], D["facebook"]] if u],
        "hasMenu": {"@type": "Menu", "name": t["menu_h"], "url": url(key) + "#meny", "hasMenuSection": sections}}
    return json.dumps(data, ensure_ascii=False)

def schema_drinks(lang, key):
    t = T[lang]
    secs = []
    for k in ("draft", "wine", "cocktails", "shots", "zero"):
        g = D["drinks"][k]
        secs.append({"@type": "MenuSection", "name": g[lang]["title"], "hasMenuItem": [
            {"@type": "MenuItem", "name": nm(i["name"], lang), **({"description": i[lang]} if i.get(lang) else {})} for i in g["items"] if not i.get("draft_item") and not i.get("hidden")]})
    data = {"@context": "https://schema.org", "@type": "Menu", "name": t["drinks_h"] + " – " + D["name"], "url": url(key), "inLanguage": lang,
            "hasMenuSection": secs, "offeredBy": {"@id": SITE + "/#restaurang"}}
    return json.dumps(data, ensure_ascii=False)

def head(key, title, desc, og_img, schema):
    lang = PAGES[key][0]; r = root(key)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
{SEARCHMETA if PREVIEW else ""}<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url(key)}">
<link rel="alternate" hreflang="sv" href="{url(key.replace('_en','_sv'))}">
<link rel="alternate" hreflang="en" href="{url(key.replace('_sv','_en'))}">
<link rel="alternate" hreflang="x-default" href="{url(key.replace('_en','_sv'))}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#1b1410">
<link rel="icon" href="{r}favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" href="{r}favicon-96.png" sizes="96x96">
<link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<meta property="og:type" content="restaurant">
<meta property="og:site_name" content="{e(D['name'])}">
<meta property="og:locale" content="{'sv_SE' if lang=='sv' else 'en_GB'}">
<meta property="og:locale:alternate" content="{'en_GB' if lang=='sv' else 'sv_SE'}">
<meta property="og:url" content="{url(key)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/img/{og_img}">
<meta property="og:image:alt" content="{e(D['name'])} – {e(D['slogan'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{r}assets/fonts/oswald-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/site.css">
<script type="application/ld+json">{schema}</script>
</head>
<body>
"""

def topnav(key):
    lang = PAGES[key][0]; t = T[lang]; home = "home_" + lang; dr = "drinks_" + lang
    return f"""<nav class="top" aria-label="{'Huvudmeny' if lang=='sv' else 'Main menu'}"><div class="wrap">
  <a class="brand" href="{href(key, home)}"><img src="{root(key)}img/logo-vit.png" width="360" height="414" alt="" aria-hidden="true">{e(D['name'])}</a>
  <div class="links"><a href="{href(key, home, '#meny')}">{t['menu']}</a><a href="{href(key, dr)}">{t['drinks']}</a><a href="{href(key, home, '#besok')}">{t['find']}</a><a href="{href(key, ALT[key])}" hreflang="{'en' if lang=='sv' else 'sv'}" lang="{'en' if lang=='sv' else 'sv'}">{t['lang']}</a></div>
</div></nav>
"""

def bottomnav(key):
    lang = PAGES[key][0]; t = T[lang]; home = "home_" + lang
    return f"""<nav class="dock" aria-label="{'Snabbval' if lang=='sv' else 'Quick links'}">
  <a href="{href(key, home, '#meny')}" data-ev="se_menyn"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h14v16H5zM8 8h8M8 12h8M8 16h5"/></svg>{t['menu']}</a>
  <a class="hot" href="tel:{D['phone_tel']}" data-ev="ring"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h4l2 5-3 2a12 12 0 0 0 5 5l2-3 5 2v4a2 2 0 0 1-2 2A17 17 0 0 1 4 5a2 2 0 0 1 2-2z"/></svg>{t['order']}</a>
  <a href="{D['maps']}" data-ev="vagbeskrivning"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/></svg>{t['find']}</a>
</nav>
"""

def footer(key):
    lang = PAGES[key][0]; t = T[lang]
    hj = HOURS_JS % json.dumps([[h["day"], h["open"], h["close"]] for h in D["hours"]])
    return f"""<footer><div class="wrap">{e(D['name'])} {t['foot']} {e(D['company'])} · {e(D['street'])}, {e(D['city'])} · <a href="tel:{D['phone_tel']}">{e(D['phone_display'])}</a> · {t['sister']} <a href="{D['sister_url']}" data-ev="systerkrog">{t['sister_name']}</a></div></footer>
<div id="ck" role="dialog" aria-live="polite" aria-label="Cookies" hidden>
  <p>{t['ck_text']}</p>
  <div><button type="button" id="ck-yes">{t['ck_yes']}</button><button type="button" id="ck-no">{t['ck_no']}</button></div>
</div>
<script>
(function(){{
  var ID='{D['ga_id']}', KEY='dockside-ck', box=document.getElementById('ck');
  var get=function(){{try{{return localStorage.getItem(KEY)}}catch(e){{return null}}}};
  var set=function(v){{try{{localStorage.setItem(KEY,v)}}catch(e){{}}}};
  window.dataLayer=window.dataLayer||[];
  function gtag(){{dataLayer.push(arguments)}}
  window.gtag=gtag;
  // Consent Mode: allt nekat tills besökaren godkänner
  gtag('consent','default',{{analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'}});
  var loaded=false;
  function load(){{
    if(loaded)return; loaded=true;
    gtag('consent','update',{{analytics_storage:'granted'}});
    var s=document.createElement('script'); s.async=true; s.src='https://www.googletagmanager.com/gtag/js?id='+ID; document.head.appendChild(s);
    gtag('js',new Date()); gtag('config',ID,{{anonymize_ip:true}});
  }}
  function track(name,label){{ if(loaded) gtag('event',name,{{link_text:label,page_language:document.documentElement.lang}}); }}
  document.addEventListener('click',function(e){{
    var a=e.target.closest&&e.target.closest('a'); if(!a)return;
    var h=a.getAttribute('href')||'', ev=a.getAttribute('data-ev'), l=a.textContent.trim();
    if(ev) track(ev,l);
    else if(h.indexOf('tel:')===0) track('ring',l);
    else if(h.indexOf('google.com/maps')>-1) track('vagbeskrivning',l);
    else if(h.indexOf('foodplanet')>-1) track('bestall_foodplanet',l);
  }});
{hj}  var c=get();
  if(c==='yes') load(); else if(c!=='no') box.hidden=false;
  document.getElementById('ck-yes').onclick=function(){{set('yes');box.hidden=true;load();}};
  document.getElementById('ck-no').onclick=function(){{set('no');box.hidden=true;}};
  var f=document.querySelector('footer .wrap');
  if(f){{var b=document.createElement('button');b.type='button';b.className='linkbtn';b.textContent='{t['cookies']}';b.onclick=function(){{box.hidden=false;}};f.appendChild(document.createTextNode(' · '));f.appendChild(b);}}
}})();
</script>
</body>
</html>
"""

def home(key):
    lang = PAGES[key][0]; t = T[lang]; r = root(key); dr = "drinks_" + lang
    fp = D["foodplanet_url"]
    news = "".join(f"""<article class="news">{pic(r, n['img'], n[lang]['title'], sizes='(max-width:760px) 100vw, 30vw')}<div><h3>{e(n[lang]['title'])}</h3><p>{e(n[lang]['text'])}</p></div></article>""" for n in D["news"])
    menu_secs = ""
    for s in D["menu"]:
        photo = (f'<figure class="photo">{pic(r, s["img"], s["img_alt"][lang])}</figure>') if s.get("img") else ""
        base = f'<p class="base">{e(s[lang]["base"])}</p>' if s[lang]["base"] else ""
        menu_secs += f'<div class="sect{"" if photo else " solo"}" id="{s["id"]}"><div><h3>{e(s[lang]["title"])}</h3>{base}{items_html(s["items"], lang)}</div>{photo}</div>'
    grill_cards = ""; grill_list = []
    for it in D["grill"]["items"]:
        if it.get("img"):
            grill_cards += f'<article class="gc">{pic(r, it["img"], it["img_alt"][lang], sizes="(max-width:760px) 100vw, 33vw")}<div><div class="row"><h3>{e(nm(it["name"], lang))}</h3><span class="p">{e(it["price"])}</span></div><p>{e(it[lang])}</p></div></article>'
        else:
            grill_list.append(it)
    if grill_list:
        grill_cards += '<article class="gc glist">' + items_html(grill_list, lang) + '</article>'
    draft = "".join(f"<li><b>{e(nm(i['name'], lang))}</b><span>{e(i['price'])} kr{' (' + e(i['sizes'][lang]) + ')' if i.get('sizes') and '·' not in i['sizes'][lang] and i['sizes'][lang] else ''}</span></li>" for i in D["drinks"]["draft"]["items"] if not i.get("hidden"))
    draft_note = e(D["drinks"]["draft"][lang]["note"])
    fp_note = "Beställ via Foodplanet när vi har öppet." if lang == "sv" else "Order via Foodplanet during opening hours."
    deliv = (f'<span class="fp-closed">{fp_note}</span><a class="fp-open" hidden href="{fp}" data-ev="bestall_foodplanet">{t["delivery_t"]}</a>') if fp else e(fp_note)
    fp_btn = f'<a class="btn o fp-open" hidden href="{fp}" data-ev="bestall_foodplanet">{t["order_fp"]}</a>' if fp else ""
    return head(key, t["title_home"], t["desc_home"], "diavola-1600.jpg", schema_restaurant(lang, key)) + topnav(key) + f"""
<header class="hero">
  {pic(r, 'diavola', 'Napolitansk Diavola-pizza nygräddad med leopardprickig kant' if lang=='sv' else 'Neapolitan Diavola pizza, fresh from the oven', sizes='100vw', cls='bg', eager=True)}
  <div class="wrap band">
    <p class="kicker">{t['kicker']}</p>
    <h1>{e(D['name'])}</h1>
    <p class="slogan">{e(D['slogan'])}</p>
    <p class="lead">{t['lead']}</p>
    <div class="btns">
      <a class="btn big" href="tel:{D['phone_tel']}"><span>{t['take']}</span><small>{t['call']} {e(D['phone_display'])}</small></a>
      <a class="btn o" href="#meny" data-ev="se_menyn">{t['seemenu']}</a>{fp_btn}
    </div>
  </div>
</header>

<section class="band lounge" aria-label="{t['lounge']}"><div class="wrap strip">
  {pic(r, 'bar-interior', 'Baren på Dockside Downtown med glasställ, gröna lampor och pizzaugnen i bakgrunden' if lang=='sv' else 'The bar at Dockside Downtown with glass racks, green lamps and the pizza oven behind', sizes='(max-width:760px) 100vw, 50vw', cls='wide')}
  {pic(r, 'exterior', 'Entrén på Kungsgatan 22 med uteservering och ljusslingor' if lang=='sv' else 'The entrance at Kungsgatan 22 with outdoor seating and string lights', sizes='(max-width:760px) 50vw, 25vw')}
  {pic(r, 'door', 'Dörren med Dockside Downtowns ankarlogga' if lang=='sv' else 'The front door with the Dockside Downtown anchor logo', sizes='(max-width:760px) 50vw, 25vw')}
</div></section>

<section class="band newsband" id="aktuellt"><div class="wrap">
  <h2>{t['news_h']}</h2>
  <div class="ng">{news}</div>
</div></section>

<main>
<section class="band grill" id="grill"><div class="wrap">
  <h2>{e(D['grill'][lang]['title'])}</h2>
  <p class="sub">{e(D['grill'][lang]['lead'])}</p>
  <div class="gg">{grill_cards}</div>
</div></section>

<section class="band menu" id="meny"><div class="wrap">
  <h2>{t['menu_h']}</h2>
  <p class="sub">{e(D['menu_month'][lang])} · {t['prices']}</p>
  {menu_secs}
  <p class="allergy">{t['allergy']}</p>
</div></section>

<section class="band bar" id="bar"><div class="wrap bg2">
  <div>
    <h2>{t['bar_h']}</h2>
    <p class="sub">{t['bar_lead']}</p>
    <p class="base">{draft_note}</p><ul class="taps">{draft}</ul>
    <a class="btn" href="{href(key, dr)}" data-ev="dryckeslista">{t['bar_cta']}</a>
  </div>
  <div class="barpics">
    {pic(r, 'neon', 'Neonskylt med texten Cocktails & Dreams i baren' if lang=='sv' else 'Cocktails & Dreams neon sign in the bar', sizes='(max-width:760px) 50vw, 22vw')}
    {pic(r, 'tap-bryggmastarens', 'Ölkran med Bryggmästarens Premium Gold' if lang=='sv' else 'Bryggmästarens Premium Gold beer tap', sizes='(max-width:760px) 50vw, 22vw')}
  </div>
</div></section>
</main>

<section class="band visit" id="besok"><div class="wrap">
  <h2>{t['visit_h']}</h2>
  <div class="vg">
    <div><h3>{t['addr']}</h3><p><a href="{D['maps']}">{e(D['street'])}<br>{e(D['postal'])} {e(D['city'])}</a></p></div>
    <div><h3>{t['takeaway']}</h3><p><a href="tel:{D['phone_tel']}">{t['call']} {e(D['phone_display'])}</a></p></div>
    <div><h3>{t['booking']}</h3><p>{t['booking_t']}</p></div>
    <div><h3>{t['delivery']}</h3><p>{deliv}</p></div>
    <div><h3>{t['outdoor']}</h3><p>{t['outdoor_t']}</p></div>
    <div><h3>{t['hours']}</h3><p>{hours_rows(lang)}</p><p class="small">{t['hours_note']} <a href="{D['maps']}">{t['gprofile']}</a>.</p></div>
  </div>
</div></section>
""" + bottomnav(key) + footer(key)

def drinks(key):
    lang = PAGES[key][0]; t = T[lang]; r = root(key); home = "home_" + lang
    secs = ""
    pics = {"draft": ("tap-murphys", "Ölkran med Murphy's Irish Stout" if lang == "sv" else "Murphy's Irish Stout tap"),
            "cocktails": ("bloody-mary", "Två Bloody Mary med selleri i baren" if lang == "sv" else "Two Bloody Marys with celery at the bar"),
            "wine": ("bar-sign", "Upplyst BAR-skylt under hyllan med öl" if lang == "sv" else "Lit BAR sign beneath a shelf of beers")}
    for k in ("draft", "wine", "cocktails", "shots", "zero"):
        g = D["drinks"][k]
        note = f'<p class="base">{e(g[lang]["note"])}</p>' if g[lang]["note"] else ""
        photo = f'<figure class="photo">{pic(r, pics[k][0], pics[k][1])}</figure>' if k in pics else ""
        secs += f'<div class="sect{"" if photo else " solo"}" id="{k}"><div><h3>{e(g[lang]["title"])}</h3>{note}{items_html(g["items"], lang, show_suggest=PREVIEW)}</div>{photo}</div>'
    return head(key, t["title_drinks"], t["desc_drinks"], "neon-1600.jpg", schema_drinks(lang, key)) + topnav(key) + f"""
<header class="band phead"><div class="wrap">
  <p class="kicker">{e(D['name'])} · {e(D['street'])}</p>
  <h1>{t['drinks_h']}</h1>
  <p class="lead">{t['drinks_lead']}</p>
</div></header>
<main>
<section class="band menu"><div class="wrap">
  <p class="sub">{e(D['drinks_updated'][lang])}</p>
  {secs}
  <p class="allergy">{'Vi serverar inte alkohol till personer under 18 år och ber om legitimation.' if lang=='sv' else 'We do not serve alcohol to anyone under 18 and may ask for ID.'}</p>
  <p><a class="btn" href="{href(key, home)}">{t['back']}</a></p>
</div></section>
</main>
""" + bottomnav(key) + footer(key)

def sitemap():
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for k in PAGES:
        sv, en = k.replace("_en", "_sv"), k.replace("_sv", "_en")
        out.append(f'  <url><loc>{url(k)}</loc><lastmod>{TODAY}</lastmod>'
                   f'<xhtml:link rel="alternate" hreflang="sv" href="{url(sv)}"/><xhtml:link rel="alternate" hreflang="en" href="{url(en)}"/></url>')
    out.append("</urlset>")
    return "\n".join(out) + "\n"

if __name__ == "__main__":
    for k, (lang, path) in PAGES.items():
        os.makedirs(path or ".", exist_ok=True)
        html_ = home(k) if k.startswith("home") else drinks(k)
        open(os.path.join(path, "index.html"), "w", encoding="utf-8").write(html_)
        print("skrev", os.path.join(path, "index.html"), len(html_), "byte")
    open("sitemap.xml", "w").write(sitemap())
    print("skrev sitemap.xml")
