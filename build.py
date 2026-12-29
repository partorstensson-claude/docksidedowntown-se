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

LANGS = ["sv", "en", "de", "da", "pl", "lt"]
LOCALE = {"sv": "sv_SE", "en": "en_GB", "de": "de_DE", "da": "da_DK", "pl": "pl_PL", "lt": "lt_LT"}
LANGNAME = {"sv": "Svenska", "en": "English", "de": "Deutsch", "da": "Dansk", "pl": "Polski", "lt": "Lietuvių"}
DRINKSLUG = {"sv": "dryck/", "en": "drinks/", "de": "getraenke/", "da": "drikkevarer/", "pl": "napoje/", "lt": "gerimai/"}
PAGES = {}
for _l in LANGS:
    _base = "" if _l == "sv" else _l + "/"
    PAGES["home_" + _l] = (_l, _base)
    PAGES["drinks_" + _l] = (_l, _base + DRINKSLUG[_l])
kind = lambda key: key.split("_")[0]

# Lägg in översättningar (data/i18n.json) i datan, så att varje text har en nyckel per språk.
TR = json.load(open(os.path.join(os.path.dirname(__file__) or ".", "data/i18n.json"), encoding="utf-8"))
MISSING = set()
def _tr(lang, sv, en):
    if sv in TR.get(lang, {}): return TR[lang][sv]
    if any(ch.isalpha() for ch in sv.replace("cl", "")): MISSING.add((lang, sv))
    return en if any(ch.isalpha() for ch in sv.replace("cl", "")) else sv
def localize(o):
    if isinstance(o, dict):
        if "sv" in o and "en" in o:
            for l in LANGS[2:]:
                if l in o: continue
                if isinstance(o["sv"], str): o[l] = _tr(l, o["sv"], o["en"]) if o["sv"] else ""
                elif isinstance(o["sv"], dict): o[l] = {k: (_tr(l, v, o["en"].get(k, v)) if v else "") for k, v in o["sv"].items()}
        for k, v in list(o.items()):
            if k not in LANGS: localize(v)
    elif isinstance(o, list):
        for x in o: localize(x)
localize(D)

def langmenu(key):
    lang = PAGES[key][0]
    items = "".join(f'<li><a href="{href(key, kind(key) + "_" + l)}" hreflang="{l}" lang="{l}"{" aria-current=\"true\"" if l == lang else ""}>{LANGNAME[l]}</a></li>' for l in LANGS)
    return (f'<details class="lang"><summary aria-label="Language / Språk"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18"/></svg>{lang.upper()}</summary><ul>{items}</ul></details>')

T = {"home_sv": "home_en", "home_en": "home_sv", "drinks_sv": "drinks_en", "drinks_en": "drinks_sv"}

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

T["sv"].update(cuisine=["Napolitansk pizza", "Pizza", "Grill", "Hamburgare"], amen=["Uteservering", "Avhämtning", "Glutenfri pizzabotten"],
   nav_main="Huvudmeny", nav_quick="Snabbval", fp_note="Beställ via Foodplanet när vi har öppet.",
   a_hero="Napolitansk Diavola-pizza nygräddad med leopardprickig kant", a_bar="Baren på Dockside Downtown med glasställ, gröna lampor och pizzaugnen i bakgrunden",
   a_ext="Entrén på Kungsgatan 22 med uteservering och ljusslingor", a_door="Dörren med Dockside Downtowns ankarlogga",
   a_neon="Neonskylt med texten Cocktails & Dreams i baren", a_tap="Ölkran med Bryggmästarens Premium Gold",
   a_murphy="Ölkran med Murphy's Irish Stout", a_bm="Två Bloody Mary med selleri i baren", a_barsign="Upplyst BAR-skylt under hyllan med öl",
   age="Vi serverar inte alkohol till personer under 18 år och ber om legitimation.")
T["en"].update(cuisine=["Neapolitan pizza", "Pizza", "Grill", "Burgers"], amen=["Outdoor seating", "Takeaway", "Gluten-free pizza base"],
   nav_main="Main menu", nav_quick="Quick links", fp_note="Order via Foodplanet during opening hours.",
   a_hero="Neapolitan Diavola pizza, fresh from the oven", a_bar="The bar at Dockside Downtown with glass racks, green lamps and the pizza oven behind",
   a_ext="The entrance at Kungsgatan 22 with outdoor seating and string lights", a_door="The front door with the Dockside Downtown anchor logo",
   a_neon="Cocktails & Dreams neon sign in the bar", a_tap="Bryggmästarens Premium Gold beer tap",
   a_murphy="Murphy's Irish Stout tap", a_bm="Two Bloody Marys with celery at the bar", a_barsign="Lit BAR sign beneath a shelf of beers",
   age="We do not serve alcohol to anyone under 18 and may ask for ID.")
T["de"] = dict(menu="Speisekarte", order="Bestellen", find="Anfahrt", drinks="Bar & Getränke", lang="Sprache", call="Anrufen",
   kicker="Bar · Pizza · Grill · Kungsgatan 22, Karlshamn",
   lead="Die Eckkneipe in der Kungsgatan. Neapolitanische Pizza aus dem heißen Ofen, Grill, kaltes Bier und gute Cocktails – hier essen oder anrufen und abholen.",
   take="Zum Mitnehmen bestellen", seemenu="Zur Speisekarte", menu_h="Speisekarte", prices="Alle Preise in schwedischen Kronen (SEK)",
   allergy="Fragen Sie unser Personal nach Allergenen und Herkunft – wir helfen gern.",
   news_h="Aktuelles", bar_h="Die Bar", bar_lead="Vier Biere vom Fass, Hausweine und Prosecco und ein paar richtig gute Cocktails. Setz dich an die Bar oder in die Lounge.",
   bar_cta="Zur Getränkekarte", visit_h="Komm vorbei", addr="Adresse", takeaway="Abholung", booking="Reservierung",
   booking_t="Wir nehmen keine Reservierungen – komm einfach vorbei, meistens ist Platz.", delivery="Lieferung", delivery_t="Bestellen über Foodplanet.",
   outdoor="Außenbereich", outdoor_t="Vor dem Haus und im Hinterhof.", hours="Öffnungszeiten",
   hours_note="Abweichende Zeiten an Feiertagen siehst du in unserem", gprofile="Google-Profil",
   foot="wird betrieben von", sister="Schwesterrestaurant von", sister_name="Dockside Vägga Mat & Brygga",
   cookies="Cookie-Einstellungen", drinks_h="Bar & Getränke", drinks_lead="Fassbier, Hausweine, Prosecco, Cocktails und Alkoholfreies. Alle Preise in SEK.",
   back="Zur Startseite", suggest="Vorschlag", lounge="Bar und Lounge", ck_text="Wir möchten Cookies von Google Analytics verwenden, um unsere Besucher zu zählen – nur für unsere eigene Statistik. Einverstanden?",
   ck_yes="Akzeptieren", ck_no="Ablehnen", order_fp="Lieferung über Foodplanet",
   title_home="Dockside Downtown Karlshamn – Pizza, Grill & Bar in der Kungsgatan",
   desc_home="Restaurant, Grill und Bar in der Kungsgatan 22 in Karlshamn, Schweden. Neapolitanische Pizza, Gegrilltes, Fassbier und Cocktails. Keine Reservierung – einfach vorbeikommen oder +46 454 120 90 anrufen und abholen.",
   title_drinks="Bar & Getränke – Bier, Wein und Cocktails | Dockside Downtown Karlshamn",
   desc_drinks="Getränkekarte im Dockside Downtown, Kungsgatan 22, Karlshamn: vier Fassbiere, Hausweine und Prosecco, Cocktails und Alkoholfreies – mit Preisen.",
   cuisine=["Neapolitanische Pizza", "Pizza", "Grill", "Burger"], amen=["Außenbereich", "Zum Mitnehmen", "Glutenfreier Pizzaboden"],
   nav_main="Hauptmenü", nav_quick="Schnellzugriff", fp_note="Lieferung über Foodplanet während der Öffnungszeiten.",
   a_hero="Neapolitanische Pizza Diavola, frisch aus dem Ofen", a_bar="Die Bar im Dockside Downtown mit Gläserregal, grünen Lampen und dem Pizzaofen im Hintergrund",
   a_ext="Der Eingang in der Kungsgatan 22 mit Außenbereich und Lichterketten", a_door="Die Eingangstür mit dem Anker-Logo von Dockside Downtown",
   a_neon="Neonschild Cocktails & Dreams in der Bar", a_tap="Zapfhahn mit Bryggmästarens Premium Gold",
   a_murphy="Zapfhahn mit Murphy's Irish Stout", a_bm="Zwei Bloody Mary mit Sellerie an der Bar", a_barsign="Beleuchtetes BAR-Schild unter einem Regal mit Bier",
   age="Wir schenken keinen Alkohol an Personen unter 18 Jahren aus und fragen nach einem Ausweis.")
T["da"] = dict(menu="Menu", order="Bestil", find="Find os", drinks="Bar & drikkevarer", lang="Sprog", call="Ring",
   kicker="Bar · Pizza · Grill · Kungsgatan 22, Karlshamn",
   lead="Kvarterets værtshus på Kungsgatan. Napolitansk pizza fra den varme ovn, grill, kold øl og gode drinks – spis her eller ring og hent.",
   take="Bestil takeaway", seemenu="Se menuen", menu_h="Menuen", prices="Alle priser i svenske kroner (SEK)",
   allergy="Spørg personalet om allergener og oprindelse – vi hjælper gerne.",
   news_h="Aktuelt", bar_h="Baren", bar_lead="Fire slags fadøl, husets vine og bobler og et par rigtig gode drinks. Sæt dig i baren eller i loungen.",
   bar_cta="Se hele drikkekortet", visit_h="Kig forbi", addr="Adresse", takeaway="Takeaway", booking="Bordbestilling",
   booking_t="Vi tager ikke imod bestillinger – kom bare ind, der plejer at være plads.", delivery="Levering", delivery_t="Bestil via Foodplanet.",
   outdoor="Udeservering", outdoor_t="Foran og i baggården.", hours="Åbningstider",
   hours_note="Ændrede åbningstider omkring helligdage kan ses på vores", gprofile="Google-profil",
   foot="drives af", sister="Søsterrestaurant til", sister_name="Dockside Vägga Mat & Brygga",
   cookies="Cookie-indstillinger", drinks_h="Bar & drikkevarer", drinks_lead="Fadøl, husets vine, bobler, drinks og alkoholfrit. Alle priser i SEK.",
   back="Til forsiden", suggest="Forslag", lounge="Baren og loungen", ck_text="Vi vil gerne bruge cookies fra Google Analytics til at tælle besøgende – kun til vores egen statistik. Er det okay?",
   ck_yes="Accepter", ck_no="Afvis", order_fp="Bestil levering via Foodplanet",
   title_home="Dockside Downtown Karlshamn – pizza, grill & bar på Kungsgatan",
   desc_home="Værtshus, grill og bar på Kungsgatan 22 i Karlshamn, Sverige. Napolitansk pizza, grillmad, fadøl og drinks. Ingen bordbestilling – kig forbi eller ring +46 454 120 90 og hent.",
   title_drinks="Bar & drikkevarer – øl, vin og drinks | Dockside Downtown Karlshamn",
   desc_drinks="Drikkekort på Dockside Downtown, Kungsgatan 22, Karlshamn: fire fadøl, husets vine og bobler, drinks og alkoholfrit – med priser.",
   cuisine=["Napolitansk pizza", "Pizza", "Grill", "Burgere"], amen=["Udeservering", "Takeaway", "Glutenfri pizzabund"],
   nav_main="Hovedmenu", nav_quick="Genveje", fp_note="Bestil via Foodplanet, når vi har åbent.",
   a_hero="Napolitansk Diavola-pizza, frisk fra ovnen", a_bar="Baren på Dockside Downtown med glasreoler, grønne lamper og pizzaovnen i baggrunden",
   a_ext="Indgangen på Kungsgatan 22 med udeservering og lyskæder", a_door="Døren med Dockside Downtowns ankerlogo",
   a_neon="Neonskilt med teksten Cocktails & Dreams i baren", a_tap="Fadølshane med Bryggmästarens Premium Gold",
   a_murphy="Fadølshane med Murphy's Irish Stout", a_bm="To Bloody Mary med selleri i baren", a_barsign="Oplyst BAR-skilt under en hylde med øl",
   age="Vi serverer ikke alkohol for personer under 18 år og beder om legitimation.")
T["pl"] = dict(menu="Menu", order="Zamów", find="Dojazd", drinks="Bar i napoje", lang="Język", call="Zadzwoń",
   kicker="Bar · Pizza · Grill · Kungsgatan 22, Karlshamn",
   lead="Osiedlowa knajpa przy Kungsgatan. Neapolitańska pizza z gorącego pieca, grill, zimne piwo i dobre drinki – zjedz na miejscu lub zadzwoń i odbierz.",
   take="Zamów na wynos", seemenu="Zobacz menu", menu_h="Menu", prices="Wszystkie ceny w koronach szwedzkich (SEK)",
   allergy="Zapytaj obsługę o alergeny i pochodzenie produktów – chętnie pomożemy.",
   news_h="Aktualności", bar_h="Bar", bar_lead="Cztery piwa z beczki, wina domowe i musujące oraz kilka naprawdę dobrych drinków. Usiądź przy barze lub w strefie lounge.",
   bar_cta="Zobacz całą kartę napojów", visit_h="Wpadnij do nas", addr="Adres", takeaway="Na wynos", booking="Rezerwacje",
   booking_t="Nie przyjmujemy rezerwacji – po prostu wejdź, zwykle jest miejsce.", delivery="Dostawa", delivery_t="Zamów przez Foodplanet.",
   outdoor="Ogródek", outdoor_t="Przed wejściem i na podwórzu.", hours="Godziny otwarcia",
   hours_note="Zmienione godziny w święta znajdziesz w naszym", gprofile="profilu Google",
   foot="jest prowadzony przez", sister="Siostrzana restauracja", sister_name="Dockside Vägga Mat & Brygga",
   cookies="Ustawienia cookies", drinks_h="Bar i napoje", drinks_lead="Piwo z beczki, wina domowe, musujące, drinki i napoje bezalkoholowe. Wszystkie ceny w SEK.",
   back="Strona główna", suggest="Propozycja", lounge="Bar i lounge", ck_text="Chcielibyśmy używać plików cookie Google Analytics, aby liczyć odwiedzających – wyłącznie do własnych statystyk. Zgoda?",
   ck_yes="Akceptuję", ck_no="Odrzucam", order_fp="Zamów dostawę przez Foodplanet",
   title_home="Dockside Downtown Karlshamn – pizza, grill i bar przy Kungsgatan",
   desc_home="Restauracja, grill i bar przy Kungsgatan 22 w Karlshamn w Szwecji. Neapolitańska pizza, dania z grilla, piwo z beczki i drinki. Bez rezerwacji – wpadnij lub zadzwoń +46 454 120 90 i odbierz na wynos.",
   title_drinks="Bar i napoje – piwo, wino i drinki | Dockside Downtown Karlshamn",
   desc_drinks="Karta napojów w Dockside Downtown, Kungsgatan 22, Karlshamn: cztery piwa z beczki, wina domowe i musujące, drinki i napoje bezalkoholowe – z cenami.",
   cuisine=["Pizza neapolitańska", "Pizza", "Grill", "Burgery"], amen=["Ogródek", "Na wynos", "Bezglutenowy spód do pizzy"],
   nav_main="Menu główne", nav_quick="Skróty", fp_note="Zamów przez Foodplanet w godzinach otwarcia.",
   a_hero="Neapolitańska pizza Diavola prosto z pieca", a_bar="Bar w Dockside Downtown z półką na kieliszki, zielonymi lampami i piecem do pizzy w tle",
   a_ext="Wejście przy Kungsgatan 22 z ogródkiem i girlandami świetlnymi", a_door="Drzwi z logo kotwicy Dockside Downtown",
   a_neon="Neon Cocktails & Dreams w barze", a_tap="Kran z piwem Bryggmästarens Premium Gold",
   a_murphy="Kran z piwem Murphy's Irish Stout", a_bm="Dwie Bloody Mary z selerem przy barze", a_barsign="Podświetlany napis BAR pod półką z piwami",
   age="Nie sprzedajemy alkoholu osobom poniżej 18 roku życia i możemy poprosić o dokument.")
T["lt"] = dict(menu="Meniu", order="Užsakyti", find="Kaip rasti", drinks="Baras ir gėrimai", lang="Kalba", call="Skambinti",
   kicker="Baras · Pica · Grilis · Kungsgatan 22, Karlshamn",
   lead="Jauki kvartalo užeiga Kungsgatan gatvėje. Neapolietiška pica iš karštos krosnies, grilis, šaltas alus ir geri kokteiliai – valgykite čia arba paskambinkite ir atsiimkite.",
   take="Užsakyti išsinešti", seemenu="Žiūrėti meniu", menu_h="Meniu", prices="Visos kainos Švedijos kronomis (SEK)",
   allergy="Klauskite personalo apie alergenus ir kilmę – mielai padėsime.",
   news_h="Naujienos", bar_h="Baras", bar_lead="Keturios statinės alaus rūšys, namų vynai ir putojantis bei keli tikrai geri kokteiliai. Prisėskite prie baro ar poilsio zonoje.",
   bar_cta="Visas gėrimų sąrašas", visit_h="Užsukite", addr="Adresas", takeaway="Išsinešti", booking="Staliukų rezervacija",
   booking_t="Staliukų nerezervuojame – tiesiog užeikite, vietos paprastai būna.", delivery="Pristatymas", delivery_t="Užsakykite per Foodplanet.",
   outdoor="Lauko terasa", outdoor_t="Priekyje ir kieme.", hours="Darbo laikas",
   hours_note="Pakitusį darbo laiką per šventes rasite mūsų", gprofile="Google profilyje",
   foot="priklauso bendrovei", sister="Restorano", sister_name="Dockside Vägga Mat & Brygga sesuo",
   cookies="Slapukų nustatymai", drinks_h="Baras ir gėrimai", drinks_lead="Statinės alus, namų vynai, putojantis, kokteiliai ir nealkoholiniai gėrimai. Visos kainos SEK.",
   back="Į pradžią", suggest="Pasiūlymas", lounge="Baras ir poilsio zona", ck_text="Norėtume naudoti Google Analytics slapukus lankytojams skaičiuoti – tik savo statistikai. Sutinkate?",
   ck_yes="Sutinku", ck_no="Nesutinku", order_fp="Užsakyti pristatymą per Foodplanet",
   title_home="Dockside Downtown Karlshamn – pica, grilis ir baras Kungsgatan gatvėje",
   desc_home="Restoranas, grilis ir baras Kungsgatan 22, Karlshamne, Švedijoje. Neapolietiška pica, grilio patiekalai, statinės alus ir kokteiliai. Be rezervacijos – užsukite arba skambinkite +46 454 120 90 ir atsiimkite.",
   title_drinks="Baras ir gėrimai – alus, vynas ir kokteiliai | Dockside Downtown Karlshamn",
   desc_drinks="Gėrimų sąrašas Dockside Downtown, Kungsgatan 22, Karlshamn: keturios statinės alaus rūšys, namų vynai ir putojantis, kokteiliai ir nealkoholiniai gėrimai – su kainomis.",
   cuisine=["Neapolietiška pica", "Pica", "Grilis", "Mėsainiai"], amen=["Lauko terasa", "Išsinešti", "Picos padas be glitimo"],
   nav_main="Pagrindinis meniu", nav_quick="Greitos nuorodos", fp_note="Užsakykite per Foodplanet darbo metu.",
   a_hero="Neapolietiška pica Diavola, ką tik iš krosnies", a_bar="Dockside Downtown baras su taurių lentyna, žaliomis lempomis ir picų krosnimi fone",
   a_ext="Įėjimas Kungsgatan 22 su lauko terasa ir lempučių girliandomis", a_door="Durys su Dockside Downtown inkaro logotipu",
   a_neon="Neoninė iškaba Cocktails & Dreams bare", a_tap="Bryggmästarens Premium Gold alaus čiaupas",
   a_murphy="Murphy's Irish Stout alaus čiaupas", a_bm="Dvi Bloody Mary su salieru prie baro", a_barsign="Apšviesta BAR iškaba po lentyna su alumi",
   age="Asmenims iki 18 metų alkoholio nepardavinėjame ir galime paprašyti dokumento.")

for _l, _v in {"sv": "Gin och tonic med grapefrukt och rosmarin i baren", "en": "Gin and tonic with grapefruit and rosemary at the bar", "de": "Gin Tonic mit Grapefruit und Rosmarin an der Bar", "da": "Gin og tonic med grapefrugt og rosmarin i baren", "pl": "Gin z tonikiem, grejpfrutem i rozmarynem przy barze", "lt": "Džinas su toniku, greipfrutu ir rozmarinu prie baro"}.items(): T[_l]["a_gt"] = _v

for _k, _d in {"vibe_h": {"sv": "Stämningen", "en": "The vibe", "de": "Die Stimmung", "da": "Stemningen", "pl": "Klimat", "lt": "Atmosfera"}, "vibe_lead": {"sv": "Stammisar, vänner och nya ansikten – vid baren, på uteserveringen och på bakgården.", "en": "Regulars, friends and new faces – at the bar, on the terrace and in the back yard.", "de": "Stammgäste, Freunde und neue Gesichter – an der Bar, auf der Terrasse und im Hinterhof.", "da": "Stamgæster, venner og nye ansigter – i baren, på udeserveringen og i baggården.", "pl": "Stali bywalcy, przyjaciele i nowe twarze – przy barze, w ogródku i na podwórzu.", "lt": "Nuolatiniai svečiai, draugai ir nauji veidai – prie baro, terasoje ir kieme."}, "a_full": {"sv": "Fullsatt bar en vanlig kväll på Dockside Downtown", "en": "A packed bar on an ordinary evening at Dockside Downtown", "de": "Volle Bar an einem gewöhnlichen Abend im Dockside Downtown", "da": "Fyldt bar en almindelig aften på Dockside Downtown", "pl": "Pełny bar w zwykły wieczór w Dockside Downtown", "lt": "Pilnas baras įprastą vakarą Dockside Downtown"}, "a_pint": {"sv": "En pint Murphy's Irish Stout på bardisken", "en": "A pint of Murphy's Irish Stout on the bar", "de": "Ein Pint Murphy's Irish Stout auf dem Tresen", "da": "En pint Murphy's Irish Stout på bardisken", "pl": "Pinta Murphy's Irish Stout na barze", "lt": "Murphy's Irish Stout pinta ant baro"}, "a_ute": {"sv": "Fullsatt uteservering på Kungsgatan en sommarkväll", "en": "A full terrace on Kungsgatan on a summer evening", "de": "Voller Außenbereich in der Kungsgatan an einem Sommerabend", "da": "Fyldt udeservering på Kungsgatan en sommeraften", "pl": "Pełny ogródek przy Kungsgatan w letni wieczór", "lt": "Pilna terasa Kungsgatan gatvėje vasaros vakarą"}, "a_bak": {"sv": "Bakgården med röda stolar under markis", "en": "The back yard with red chairs under an awning", "de": "Der Hinterhof mit roten Stühlen unter einer Markise", "da": "Baggården med røde stole under markise", "pl": "Podwórze z czerwonymi krzesłami pod markizą", "lt": "Kiemas su raudonomis kėdėmis po markize"}, "a_jul": {"sv": "Fasaden juldekorerad med granris och ljus", "en": "The front decorated for Christmas with greenery and lights", "de": "Die Fassade weihnachtlich geschmückt mit Tannengrün und Lichtern", "da": "Facaden julepyntet med gran og lys", "pl": "Fasada udekorowana na święta gałązkami i światełkami", "lt": "Kalėdiškai papuoštas fasadas su eglišakėmis ir lemputėmis"}, "a_friends": {"sv": "Glada gäster som skålar vid baren", "en": "Happy guests raising a glass at the bar", "de": "Fröhliche Gäste stoßen an der Bar an", "da": "Glade gæster skåler i baren", "pl": "Zadowoleni goście wznoszą toast przy barze", "lt": "Linksmi svečiai kelia taures prie baro"}, "a_fire": {"sv": "Lågor i den vedeldade pizzaugnen", "en": "Flames in the pizza oven", "de": "Flammen im Pizzaofen", "da": "Flammer i pizzaovnen", "pl": "Płomienie w piecu do pizzy", "lt": "Liepsnos picų krosnyje"}, "a_kvall": {"sv": "Kvällsstämning med gäster längs bardisken", "en": "Evening atmosphere with guests along the bar", "de": "Abendstimmung mit Gästen am Tresen", "da": "Aftenstemning med gæster langs bardisken", "pl": "Wieczorna atmosfera z gośćmi przy barze", "lt": "Vakaro nuotaika su svečiais prie baro"}}.items():
    for _l, _v in _d.items(): T[_l][_k] = _v

def phone(lang):
    return e(D["phone_display"]) if lang == "sv" else "+46 454 120 90"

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
        "image": [SITE + "/img/diavola-1600.jpg", SITE + "/img/bar-fullt-1600.jpg", SITE + "/img/exterior-800.jpg"],
        "logo": SITE + "/img/logo.png",
        "servesCuisine": t["cuisine"],
        "priceRange": "169–325 SEK", "currenciesAccepted": "SEK", "acceptsReservations": False,
        "address": {"@type": "PostalAddress", "streetAddress": D["street"], "postalCode": D["postal"], "addressLocality": D["city"], "addressRegion": D["region"], "addressCountry": "SE"},
        "hasMap": D["maps"], "openingHoursSpecification": spec,
        "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True} for n in t["amen"]],
        "parentOrganization": {"@type": "Organization", "name": D["company"]},
        "sameAs": [u for u in [D["instagram"], D["facebook"]] if u],
        "hasMenu": {"@type": "Menu", "name": t["menu_h"], "url": url(key) + "#meny", "hasMenuSection": sections}}
    return json.dumps(data, ensure_ascii=False)

def webp_size(path):
    """Bredd/höjd ur en webp med genomskinlighet (VP8X)."""
    d = open(path, "rb").read(30)
    return int.from_bytes(d[24:27], "little") + 1, int.from_bytes(d[27:30], "little") + 1

def bottles_html(items, lang, r):
    """Kort med flaskbild (img/flaskor/<img>.webp)."""
    out = []
    for it in items:
        w, h = webp_size(f"img/flaskor/{it['img']}.webp"); n = e(nm(it["name"], lang))
        out.append(f'<li><img src="{r}img/flaskor/{it["img"]}.webp" width="{w}" height="{h}" alt="{n}" loading="lazy" decoding="async">'
                   f'<div class="row"><span class="n">{n}</span><span class="p">{e(it["price"])}</span></div><p class="d">{e(it.get(lang, ""))}</p></li>')
    return '<ul class="bottles">' + "".join(out) + "</ul>"

PAUSE = {"sv": "Pausa bildspelet", "en": "Pause slideshow", "de": "Bildwechsel anhalten", "da": "Sæt billederne på pause", "pl": "Zatrzymaj pokaz", "lt": "Sustabdyti skaidres"}
def slides(r, names, lang):
    """Växlande bilder. Lägg till fler bildnamn i PICS så rullar de med."""
    if len(names) == 1: return f'<figure class="photo">{pic(r, *names[0])}</figure>'
    return f'<figure class="photo slides">{"".join(pic(r, n, a) for n, a in names)}<button type="button" aria-label="{PAUSE[lang]}" aria-pressed="false">❚❚</button></figure>'

SLIDES_JS = """<script>
document.querySelectorAll('.slides').forEach(function(f){
  var p=f.querySelectorAll('picture'),b=f.querySelector('button'),i=0,stop=matchMedia('(prefers-reduced-motion:reduce)').matches;
  function show(n){p[i].classList.remove('on');i=n%p.length;p[i].classList.add('on');}
  function mark(){b.setAttribute('aria-pressed',stop);b.textContent=stop?'\\u25B6':'\\u275A\\u275A';}
  p[0].classList.add('on');f.classList.add('js');mark();
  setInterval(function(){if(!stop&&!document.hidden)show(i+1);},4500);
  b.onclick=function(){stop=!stop;mark();if(!stop)show(i+1);};
});
</script>
"""

def schema_drinks(lang, key):
    t = T[lang]
    secs = []
    for k in ("draft", "wine", "bourbon", "calvados", "cocktails", "shots", "zero"):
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
{''.join(f'<link rel="alternate" hreflang="{l}" href="{url(kind(key) + "_" + l)}">' + chr(10) for l in LANGS)}<link rel="alternate" hreflang="x-default" href="{url(kind(key) + '_sv')}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#13212b">
<link rel="icon" href="{r}favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" href="{r}favicon-96.png" sizes="96x96">
<link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<meta property="og:type" content="restaurant">
<meta property="og:site_name" content="{e(D['name'])}">
<meta property="og:locale" content="{LOCALE[lang]}">
{''.join(f'<meta property="og:locale:alternate" content="{LOCALE[l]}">' + chr(10) for l in LANGS if l != lang)}
<meta property="og:url" content="{url(key)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/img/{og_img}">
<meta property="og:image:alt" content="{e(D['name'])} – {e(D['slogan'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{r}assets/fonts/dm-serif-display-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/site.css">
<script type="application/ld+json">{schema}</script>
</head>
<body>
"""

def topnav(key):
    lang = PAGES[key][0]; t = T[lang]; home = "home_" + lang; dr = "drinks_" + lang
    return f"""<nav class="top" aria-label="{t["nav_main"]}"><div class="wrap">
  <a class="brand" href="{href(key, home)}"><img src="{root(key)}img/logo-vit.png" width="360" height="414" alt="" aria-hidden="true">{e(D['name'])}</a>
  <div class="links"><a href="{href(key, home, '#meny')}">{t['menu']}</a><a href="{href(key, dr)}">{t['drinks']}</a><a href="{href(key, home, '#besok')}">{t['find']}</a>{langmenu(key)}</div>
</div></nav>
"""

def bottomnav(key):
    lang = PAGES[key][0]; t = T[lang]; home = "home_" + lang
    return f"""<nav class="dock" aria-label="{t["nav_quick"]}">
  <a href="{href(key, home, '#meny')}" data-ev="se_menyn"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h14v16H5zM8 8h8M8 12h8M8 16h5"/></svg>{t['menu']}</a>
  <a class="hot" href="tel:{D['phone_tel']}" data-ev="ring"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h4l2 5-3 2a12 12 0 0 0 5 5l2-3 5 2v4a2 2 0 0 1-2 2A17 17 0 0 1 4 5a2 2 0 0 1 2-2z"/></svg>{t['order']}</a>
  <a href="{D['maps']}" data-ev="vagbeskrivning"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/></svg>{t['find']}</a>
</nav>
"""

def footer(key):
    lang = PAGES[key][0]; t = T[lang]
    hj = HOURS_JS % json.dumps([[h["day"], h["open"], h["close"]] for h in D["hours"]])
    return f"""<footer><div class="wrap">{e(D['name'])} {t['foot']} {e(D['company'])} · {e(D['street'])}, {e(D['city'])} · <a href="tel:{D['phone_tel']}">{phone(lang)}</a> · {t['sister']} <a href="{D['sister_url']}" data-ev="systerkrog">{t['sister_name']}</a></div></footer>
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
    fp_note = t["fp_note"]
    deliv = (f'<span class="fp-closed">{fp_note}</span><a class="fp-open" hidden href="{fp}" data-ev="bestall_foodplanet">{t["delivery_t"]}</a>') if fp else e(fp_note)
    fp_btn = f'<a class="btn o fp-open" hidden href="{fp}" data-ev="bestall_foodplanet">{t["order_fp"]}</a>' if fp else ""
    return head(key, t["title_home"], t["desc_home"], "diavola-1600.jpg", schema_restaurant(lang, key)) + topnav(key) + f"""
<header class="hero">
  {pic(r, 'diavola', t["a_hero"], sizes='100vw', cls='bg', eager=True)}
  <div class="wrap band">
    <p class="kicker">{t['kicker']}</p>
    <h1>{e(D['name'])}</h1>
    <p class="slogan">{e(D['slogan'])}</p>
    <p class="lead">{t['lead']}</p>
    <div class="btns">
      <a class="btn big" href="tel:{D['phone_tel']}"><span>{t['take']}</span><small>{t['call']} {phone(lang)}</small></a>
      <a class="btn o" href="#meny" data-ev="se_menyn">{t['seemenu']}</a>{fp_btn}
    </div>
  </div>
</header>

<section class="band lounge" aria-label="{t['lounge']}"><div class="wrap strip">
  {pic(r, 'bar-fullt', t["a_full"], sizes='(max-width:760px) 100vw, 50vw', cls='wide')}
  {pic(r, 'exterior', t["a_ext"], sizes='(max-width:760px) 50vw, 25vw')}
  {pic(r, 'door', t["a_door"], sizes='(max-width:760px) 50vw, 25vw')}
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
    {pic(r, 'neon', t["a_neon"], sizes='(max-width:760px) 50vw, 22vw')}
    {pic(r, 'tap-bryggmastarens', t["a_tap"], sizes='(max-width:760px) 50vw, 22vw')}
  </div>
</div></section>
</main>

<section class="band vibe" id="stamning"><div class="wrap">
  <h2>{t['vibe_h']}</h2>
  <p class="sub">{t['vibe_lead']}</p>
  <div class="vibes">
    {pic(r, 'uteservering-kvall', t["a_ute"], sizes='(max-width:760px) 100vw, 50vw', cls='wide')}
    {pic(r, 'vanner-baren', t["a_friends"], sizes='(max-width:760px) 50vw, 25vw')}
    {pic(r, 'ugnseld', t["a_fire"], sizes='(max-width:760px) 50vw, 25vw')}
    {pic(r, 'julfasad', t["a_jul"], sizes='(max-width:760px) 50vw, 25vw')}
    {pic(r, 'bakgarden', t["a_bak"], sizes='(max-width:760px) 50vw, 25vw')}
    {pic(r, 'baren-kvall', t["a_kvall"], sizes='(max-width:760px) 100vw, 50vw', cls='wide')}
  </div>
</div></section>

<section class="band visit" id="besok"><div class="wrap">
  <h2>{t['visit_h']}</h2>
  <div class="vg">
    <div><h3>{t['addr']}</h3><p><a href="{D['maps']}">{e(D['street'])}<br>{e(D['postal'])} {e(D['city'])}</a></p></div>
    <div><h3>{t['takeaway']}</h3><p><a href="tel:{D['phone_tel']}">{t['call']} {phone(lang)}</a></p></div>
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
    pics = {"draft": [("murphys-pint", t["a_pint"]), ("tap-bryggmastarens", "Bryggmästarens Premium Gold")],
            "cocktails": [("drinks", t["drinks_h"]), ("bloody-mary", "Bloody Mary")]}
    for k in ("draft", "wine", "bourbon", "calvados", "cocktails", "shots", "zero"):
        g = D["drinks"][k]
        note = f'<p class="base">{e(g[lang]["note"])}</p>' if g[lang]["note"] else ""
        cards = [i for i in g["items"] if i.get("img") and not i.get("hidden")]
        rest = [i for i in g["items"] if not i.get("img")]
        photo = slides(r, pics[k], lang) if k in pics else ""
        cls = "" if photo else " solo wide" if cards else " solo"
        body = (bottles_html(cards, lang, r) if cards else "") + (items_html(rest, lang, show_suggest=PREVIEW) if rest else "")
        secs += f'<div class="sect{cls}" id="{k}"><div><h3>{e(g[lang]["title"])}</h3>{note}{body}</div>{photo}</div>'
    jump = '<nav class="jump">' + "".join(f'<a href="#{k}">{e(D["drinks"][k][lang]["title"])}</a>' for k in ("draft", "wine", "bourbon", "calvados", "cocktails", "shots", "zero")) + "</nav>"
    return head(key, t["title_drinks"], t["desc_drinks"], "neon-1600.jpg", schema_drinks(lang, key)) + topnav(key) + f"""
<header class="band phead"><div class="wrap">
  <p class="kicker">{e(D['name'])} · {e(D['street'])}</p>
  <h1>{t['drinks_h']}</h1>
  <p class="lead">{t['drinks_lead']}</p>
</div></header>
<main>
<section class="band menu"><div class="wrap">
  <p class="sub">{e(D['drinks_updated'][lang])}</p>
  {jump}
  {secs}
  <p class="allergy">{t["age"]}</p>
  <p><a class="btn" href="{href(key, home)}">{t['back']}</a></p>
</div></section>
</main>
""" + bottomnav(key) + footer(key).replace("</body>", SLIDES_JS + "</body>")

def sitemap():
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for k in PAGES:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url(kind(k) + "_" + l)}"/>' for l in LANGS)
        out.append(f'  <url><loc>{url(k)}</loc><lastmod>{TODAY}</lastmod>{alts}</url>')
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
    for l, s in sorted(MISSING): print("SAKNAR ÖVERSÄTTNING", l, ":", s)
